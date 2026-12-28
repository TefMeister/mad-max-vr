/* cbfp_hudprobe.c -- HOW THE GAME DRAWS ITS MAP, GAUGES, PROMPTS AND MENUS: one frame's draws, written to the log
 * (2026-12-28, /lm reader). A measuring tool: it changes nothing the game draws.
 *
 * madmax_vr_hud.txt beside the exe, one line, read once a second:
 *   <any word>    the word is new: the next frame is listed once, under that word (play, map, pause, ...)
 *   auto <s>      a list every <s> seconds: for the legal screens, the title and the loading picture
 * No file = off (one test of a flag per draw).
 *
 * Draws in a row that share shader, target and states make one line. A shader is named by the pass table when it is in
 * there (every gui*, 3dtext*, video, alphamask and full-screen pass is), else by the first 32 bits of its checksum, kept
 * on the shader itself (SetPrivateData).
 *   rt   BACK = the picture that is presented, by its resource; then size, the texture's format and the VIEW's format
 *   flat/persp/none   what the draw's matrix is (VS b1, w column 0 / not / no 64-byte buffer): route (a) needs the
 *        shader names only, but a GUI shader with a perspective matrix is an icon IN the world
 *   gamma             PS b2[1].x, the power the GUI shaders put on their colour
 *   reads             a texture the draw samples that was itself drawn earlier in this frame (slot, pointer): this is how
 *                     a HUD drawn into a texture of its own first, or the round mask of the minimap, shows itself
 * CopyResource and ResolveSubresource are not seen here (no hook on them). */
#include "cbfp_internal.h"

#define HUDP_FILE        "madmax_vr_hud.txt"
#define HUDP_MAX_READS   600          /* constant-buffer read-backs a frame (each one waits for the GPU) */
#define HUDP_MAX_LINES   700
#define HUDP_CB_BYTES    256u
#define HUDP_TARGETS     96           /* different render targets remembered in the listed frame */
#define HUDP_SRVS        4            /* PS t0..t3 are looked at */
static const GUID k_hudp_guid = { 0x6d6d6875, 0x6470, 0x4d61, { 0x9d, 0x01, 0x12, 0x28, 0x20, 0x26, 0x48, 0x55 } };

typedef struct {
    UINT ps; int pass; void *rt, *dsv, *reads; int reads_slot; UINT w, h; int tex_fmt, view_fmt, back, method, kind, scissor;
    D3D11_RENDER_TARGET_BLEND_DESC blend; int depth_on, stencil_on; float vp[4];
} HudpDraw;

static volatile LONG g_hudp_ask;          /* worker -> render thread: list the next frame */
int g_hudp_live;                          /* render thread: this frame is being listed */
static char g_hudp_word[64];
static ID3D11Resource *g_hudp_back;
static ID3D11Buffer *g_hudp_staging;
static HudpDraw g_hudp_last;
static int g_hudp_run, g_hudp_first, g_hudp_n, g_hudp_lines, g_hudp_reads;
static float g_hudp_m[4], g_hudp_c[4], g_hudp_gamma;
static void *g_hudp_rt[HUDP_TARGETS];
static int g_hudp_rts;

/* after a successful CreatePixelShader */
void hudp_on_create(const void *code, SIZE_T len, ID3D11PixelShader *ps) {
    if (code && ps && len >= DXBC_HEADER_BYTES) ID3D11PixelShader_SetPrivateData(ps, &k_hudp_guid, 4, (const char *)code + 4);
}

/* The first bytes of a constant buffer, through a staging copy. 0 = none bound / cannot. */
static UINT hudp_read(ID3D11DeviceContext *ctx, ID3D11Buffer *b, float out[HUDP_CB_BYTES / 4]) {
    D3D11_BUFFER_DESC d;
    D3D11_MAPPED_SUBRESOURCE m;
    D3D11_BOX box = { 0, 0, 0, 0, 1, 1 };
    UINT n = 0;
    memset(out, 0, HUDP_CB_BYTES);
    if (!b || g_hudp_reads >= HUDP_MAX_READS) return 0;
    ID3D11Buffer_GetDesc(b, &d);
    if (!g_hudp_staging) {
        ID3D11Device *dev = NULL;
        D3D11_BUFFER_DESC s;
        memset(&s, 0, sizeof s);
        s.ByteWidth = HUDP_CB_BYTES; s.Usage = D3D11_USAGE_STAGING; s.CPUAccessFlags = D3D11_CPU_ACCESS_READ;
        ID3D11DeviceContext_GetDevice(ctx, &dev);
        if (!dev) return 0;
        if (FAILED(ID3D11Device_CreateBuffer(dev, &s, NULL, &g_hudp_staging))) g_hudp_staging = NULL;
        ID3D11Device_Release(dev);
        if (!g_hudp_staging) return 0;
    }
    box.right = d.ByteWidth < HUDP_CB_BYTES ? d.ByteWidth : HUDP_CB_BYTES;
    ID3D11DeviceContext_CopySubresourceRegion(ctx, (ID3D11Resource *)g_hudp_staging, 0, 0, 0, 0, (ID3D11Resource *)b, 0, &box);
    g_hudp_reads++;
    if (SUCCEEDED(real_Map(ctx, (ID3D11Resource *)g_hudp_staging, 0, D3D11_MAP_READ, 0, &m)) && m.pData) {
        memcpy(out, m.pData, box.right);
        real_Unmap(ctx, (ID3D11Resource *)g_hudp_staging, 0);
        n = d.ByteWidth;
    }
    return n;
}

/* Was this resource a render target earlier in the listed frame? add = remember it. */
static int hudp_seen(void *r, int add) {
    int i;
    for (i = 0; i < g_hudp_rts; i++) if (g_hudp_rt[i] == r) return 1;
    if (add && g_hudp_rts < HUDP_TARGETS) g_hudp_rt[g_hudp_rts++] = r;
    return 0;
}

static void hudp_reads(ID3D11DeviceContext *ctx, HudpDraw *d) {
    ID3D11ShaderResourceView *v[HUDP_SRVS] = { NULL };
    int i;
    ID3D11DeviceContext_PSGetShaderResources(ctx, 0, HUDP_SRVS, v);
    for (i = 0; i < HUDP_SRVS; i++) {
        ID3D11Resource *r = NULL;
        if (!v[i]) continue;
        ID3D11ShaderResourceView_GetResource(v[i], &r);
        if (r && !d->reads && hudp_seen(r, 0)) { d->reads = r; d->reads_slot = i; }
        if (r) ID3D11Resource_Release(r);
        ID3D11ShaderResourceView_Release(v[i]);
    }
}

static int hudp_is_gui(int pass) {
    const char *n = pass < 0 ? "" : pass_name(pass);
    return strncmp(n, "gui", 3) == 0 || strncmp(n, "3dtext", 6) == 0;
}

static void hudp_flush(void) {
    const HudpDraw *d = &g_hudp_last;
    const D3D11_RENDER_TARGET_BLEND_DESC *b = &d->blend;
    static const char *const kind[] = { "none", "flat", "persp", "unread" };
    char name[80], reads[48];
    if (!g_hudp_run) return;
    if (d->pass >= 0) snprintf(name, sizeof name, "%s", pass_name(d->pass)); else snprintf(name, sizeof name, "ps:%08x", d->ps);
    reads[0] = 0;
    if (d->reads) snprintf(reads, sizeof reads, " reads t%d %p", d->reads_slot, d->reads);
    if (g_hudp_lines++ < HUDP_MAX_LINES)
        log_msg("hudp %d-%d x%d m%d %s rt=%s %p %ux%u fmt %d view %d%s%s | blend %d %d/%d op%d a %d/%d op%d mask %x | depth %s%s%s | "
                "%s%s at %.3f %.3f scale %.4f %.4f | c0 %.2f %.2f %.2f %.2f gamma %.3f | vp %.0f %.0f %.0fx%.0f",
                g_hudp_first, g_hudp_first + g_hudp_run - 1, g_hudp_run, d->method, name, d->back ? "BACK" : d->rt ? "tex" : "none",
                d->rt, d->w, d->h, d->tex_fmt, d->view_fmt, d->scissor ? " SCISSOR" : "", reads, b->BlendEnable, b->SrcBlend, b->DestBlend,
                b->BlendOp, b->SrcBlendAlpha, b->DestBlendAlpha, b->BlendOpAlpha, b->RenderTargetWriteMask,
                d->dsv ? "bound" : "no", d->depth_on ? " test" : "", d->stencil_on ? " STENCIL" : "", kind[d->kind], g_hudp_run > 1 ? " (first)" : "",
                (double)g_hudp_m[2], (double)g_hudp_m[3], (double)g_hudp_m[0], (double)g_hudp_m[1], (double)g_hudp_c[0], (double)g_hudp_c[1],
                (double)g_hudp_c[2], (double)g_hudp_c[3], (double)g_hudp_gamma, (double)d->vp[0], (double)d->vp[1], (double)d->vp[2], (double)d->vp[3]);
    g_hudp_run = 0;
}

/* Every draw, before it runs (cbfp_draws.c before_draw), the immediate context only. */
void hudp_draw(ID3D11DeviceContext *ctx, int method) {
    HudpDraw d;
    ID3D11PixelShader *ps = NULL;
    ID3D11RenderTargetView *rtv = NULL;
    ID3D11DepthStencilView *dsv = NULL;
    ID3D11BlendState *bs = NULL;
    ID3D11DepthStencilState *ds = NULL;
    ID3D11RasterizerState *rs = NULL;
    ID3D11Buffer *cb = NULL;
    D3D11_VIEWPORT vp[D3D11_VIEWPORT_AND_SCISSORRECT_OBJECT_COUNT_PER_PIPELINE];
    float m[HUDP_CB_BYTES / 4], c[HUDP_CB_BYTES / 4], t[HUDP_CB_BYTES / 4], factor[4];
    UINT n = 4, mask, ref, nvp = 1;
    if (!g_hudp_live || (g_draw_immediate && ctx != g_draw_immediate)) return;
    memset(&d, 0, sizeof d); memset(m, 0, sizeof m); memset(c, 0, sizeof c); memset(t, 0, sizeof t);
    d.method = method;
    d.pass = g_pass_current;                            /* the table's number for the bound shader, -1 = not in it */
    ID3D11DeviceContext_PSGetShader(ctx, &ps, NULL, NULL);
    if (ps) { if (FAILED(ID3D11PixelShader_GetPrivateData(ps, &k_hudp_guid, &n, &d.ps))) d.ps = 0; ID3D11PixelShader_Release(ps); }
    ID3D11DeviceContext_OMGetRenderTargets(ctx, 1, &rtv, &dsv);
    d.dsv = dsv;
    if (rtv) {
        ID3D11Resource *r = NULL;
        D3D11_RENDER_TARGET_VIEW_DESC vd;
        D3D11_RESOURCE_DIMENSION dim;
        ID3D11RenderTargetView_GetDesc(rtv, &vd);
        d.view_fmt = (int)vd.Format;
        ID3D11RenderTargetView_GetResource(rtv, &r);
        if (r) {
            d.rt = r; d.back = r == g_hudp_back;
            ID3D11Resource_GetType(r, &dim);
            if (dim == D3D11_RESOURCE_DIMENSION_TEXTURE2D) {
                D3D11_TEXTURE2D_DESC td;
                ID3D11Texture2D_GetDesc((ID3D11Texture2D *)r, &td);
                d.w = td.Width; d.h = td.Height; d.tex_fmt = (int)td.Format;
            }
            ID3D11Resource_Release(r);
        }
        ID3D11RenderTargetView_Release(rtv);
    }
    if (dsv) ID3D11DepthStencilView_Release(dsv);
    hudp_reads(ctx, &d);
    if (d.rt) hudp_seen(d.rt, 1);
    ID3D11DeviceContext_OMGetBlendState(ctx, &bs, factor, &mask);
    if (bs) { D3D11_BLEND_DESC bd; ID3D11BlendState_GetDesc(bs, &bd); d.blend = bd.RenderTarget[0]; ID3D11BlendState_Release(bs); }
    else d.blend.RenderTargetWriteMask = D3D11_COLOR_WRITE_ENABLE_ALL;
    ID3D11DeviceContext_OMGetDepthStencilState(ctx, &ds, &ref);
    d.depth_on = 1;
    if (ds) { D3D11_DEPTH_STENCIL_DESC dd; ID3D11DepthStencilState_GetDesc(ds, &dd); d.depth_on = dd.DepthEnable; d.stencil_on = dd.StencilEnable; ID3D11DepthStencilState_Release(ds); }
    if (!dsv) d.depth_on = d.stencil_on = 0;
    ID3D11DeviceContext_RSGetState(ctx, &rs);
    if (rs) { D3D11_RASTERIZER_DESC rd; ID3D11RasterizerState_GetDesc(rs, &rd); d.scissor = rd.ScissorEnable; ID3D11RasterizerState_Release(rs); }
    memset(vp, 0, sizeof vp);
    ID3D11DeviceContext_RSGetViewports(ctx, &nvp, vp);
    d.vp[0] = vp[0].TopLeftX; d.vp[1] = vp[0].TopLeftY; d.vp[2] = vp[0].Width; d.vp[3] = vp[0].Height;
    d.kind = 3;
    if (!d.depth_on || hudp_is_gui(d.pass)) {           /* the HUD and the screen passes: worth the read-back */
        ID3D11DeviceContext_VSGetConstantBuffers(ctx, 1, 1, &cb);
        d.kind = hudp_read(ctx, cb, m) < 64 ? 0 : is_flat_matrix(m) ? 1 : 2;
        if (cb) { ID3D11Buffer_Release(cb); cb = NULL; }
        ID3D11DeviceContext_PSGetConstantBuffers(ctx, 1, 1, &cb);
        hudp_read(ctx, cb, c);
        if (cb) { ID3D11Buffer_Release(cb); cb = NULL; }
        ID3D11DeviceContext_PSGetConstantBuffers(ctx, 2, 1, &cb);
        if (hudp_read(ctx, cb, t) < 32) t[4] = 0;
        if (cb) ID3D11Buffer_Release(cb);
    }
    if (g_hudp_run && memcmp(&d, &g_hudp_last, sizeof d) != 0) hudp_flush();
    if (!g_hudp_run) {
        g_hudp_last = d; g_hudp_first = g_hudp_n;
        g_hudp_m[0] = m[0]; g_hudp_m[1] = m[5]; g_hudp_m[2] = m[12]; g_hudp_m[3] = m[13];
        memcpy(g_hudp_c, c, sizeof g_hudp_c); g_hudp_gamma = t[4];
    }
    g_hudp_run++;
    g_hudp_n++;
}

/* The game's Present, before the real one (hk_Present). back = the swapchain's buffer 0 (not kept). */
void hudp_present(IDXGISwapChain *sc, unsigned long frame) {
    if (g_hudp_live) {
        hudp_flush();
        log_msg("hudp ---- %s frame %lu PRESENT after %d draws, %d lines%s, %d buffers read", g_hudp_word, frame, g_hudp_n, g_hudp_lines,
                g_hudp_lines > HUDP_MAX_LINES ? " (THE REST LEFT OUT)" : "", g_hudp_reads);
        g_hudp_live = 0;
    }
    if (!InterlockedExchange(&g_hudp_ask, 0)) return;
    g_hudp_back = NULL;
    if (sc && SUCCEEDED(IDXGISwapChain_GetBuffer(sc, 0, &IID_ID3D11Resource, (void **)&g_hudp_back)) && g_hudp_back)
        ID3D11Resource_Release(g_hudp_back);            /* compared, never used */
    g_hudp_n = g_hudp_lines = g_hudp_reads = g_hudp_run = g_hudp_rts = 0;
    log_msg("hudp ==== %s frame %lu: every draw until the next Present, back buffer %p", g_hudp_word, frame + 1, (void *)g_hudp_back);
    g_hudp_live = 1;
}

/* Worker thread, once a second. text = the file's first line, NULL = no file. now_ms = GetTickCount64(). */
void hudp_poll_text(const char *text, ULONGLONG now_ms) {
    static char last[64];
    static ULONGLONG at;
    char word[64];
    unsigned every = 0;
    if (!text || sscanf(text, " %63s", word) != 1) { last[0] = 0; return; }
    if (sscanf(text, " auto %u", &every) == 1 && every > 0) {
        if (now_ms - at < every * 1000ull) return;
    } else if (strcmp(word, last) == 0) {
        return;
    }
    at = now_ms;
    memcpy(last, word, sizeof last);
    memcpy(g_hudp_word, word, sizeof g_hudp_word);
    InterlockedExchange(&g_hudp_ask, 1);
}

void cbfp_poll_hud(const char *path) {
    char text[128];
    size_t n = 0;
    FILE *f = fopen(path, "rb");
    if (f) { n = fread(text, 1, sizeof text - 1, f); fclose(f); }
    text[n] = 0;
    hudp_poll_text(f ? text : NULL, GetTickCount64());
}
