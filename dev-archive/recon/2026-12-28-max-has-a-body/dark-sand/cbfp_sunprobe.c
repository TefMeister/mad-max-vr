/* cbfp_sunprobe.c -- PROBE (2026-12-28, /lm, MM-011): why the ground goes dark in first person once the game's camera tilts down.
 * madmax_vr_fp.txt:  sun_parts <bits>   which parts of the sun edit run: 1 shadow-map x and y, 2 shadow depth, 4 the shaders' camera position (7 = all)
 *                    sun_probe <n>      a new number: writes the next sun buffer, ray buffer, V*P, K and the eye's step to the log, before and after
 *                    sun_lift <m>       every lit point this much nearer the sun before the compare (how far off is the ground?)
 * The same number also copies the shadow picture (PS t14) and the depth (t0) at the sun's own draw: madmax_vr_sun_<n>_<slot>.bin
 * = width, height, slices, format, bytes a row (5 ints), then the rows. To be archived once the cause is known. */
#include "cbfp_internal.h"

volatile int g_sun_parts = 7, g_sun_probe_want = 0;
static int g_done[2], g_drawn;
static const void *g_sun_res;
volatile float g_sun_lift = 0.0f;

static void rows(const char *what, const float *m, int n) {
    for (int i = 0; i < n; i++) log_msg("sunprobe %s r%d %.9g %.9g %.9g %.9g", what, i, m[i * 4], m[i * 4 + 1], m[i * 4 + 2], m[i * 4 + 3]);
}

/* kind 0 = the sun's 768 bytes, 1 = the rays' 80; after = 0 before the edit, 1 after it. */
void sunprobe(int kind, int after, const float *c, const float e[3]) {
    static int now[2];
    if (!g_sun_probe_want) return;
    if (!after) { now[kind] = g_done[kind] != g_sun_probe_want && headk_this_frame(); }
    if (!now[kind]) return;
    if (!after) {
        log_msg("sunprobe %d kind %d frame %lu", g_sun_probe_want, kind, g_frame);
        rows("vp", g_shared_vp, 4); rows("K", headk_this_frame(), 4); rows("E", headk_e_this_frame(), 4);
        if (e) log_msg("sunprobe eye step %.6f %.6f %.6f", (double)e[0], (double)e[1], (double)e[2]);
        rows("cam", g_shared_cam, 1);
    }
    rows(after ? (kind ? "ray-after" : "sun-after") : (kind ? "ray-before" : "sun-before"), c, kind ? 5 : 48);
    if (after) { g_done[kind] = g_sun_probe_want; now[kind] = 0; }
}

void sunprobe_res(const void *res) { g_sun_res = res; }

static void keep_texture(ID3D11DeviceContext *ctx, UINT slot) {
    ID3D11ShaderResourceView *v = NULL;
    ID3D11Resource *r = NULL;
    ID3D11Texture2D *t = NULL, *st = NULL;
    ID3D11Device *dev = NULL;
    D3D11_TEXTURE2D_DESC d;
    ctx->lpVtbl->PSGetShaderResources(ctx, slot, 1, &v);
    if (!v) { log_msg("sunprobe: nothing bound at t%u", slot); return; }
    v->lpVtbl->GetResource(v, &r);
    v->lpVtbl->Release(v);
    if (r && SUCCEEDED(r->lpVtbl->QueryInterface(r, &IID_ID3D11Texture2D, (void **)&t))) {
        HRESULT hr;
        UINT want;
        t->lpVtbl->GetDesc(t, &d);
        want = d.ArraySize;
        d.Usage = D3D11_USAGE_STAGING; d.BindFlags = 0; d.CPUAccessFlags = D3D11_CPU_ACCESS_READ; d.MiscFlags = 0;
        ctx->lpVtbl->GetDevice(ctx, &dev);
        hr = dev->lpVtbl->CreateTexture2D(dev, &d, NULL, &st);
        log_msg("sunprobe: t%u is %u x %u, %u slices, %u mips, format %d, samples %u: copy %s", slot, d.Width, d.Height, want, d.MipLevels,
                (int)d.Format, d.SampleDesc.Count, SUCCEEDED(hr) ? "made" : "refused");
        if (SUCCEEDED(hr)) {
            char name[64];
            FILE *f;
            ctx->lpVtbl->CopyResource(ctx, (ID3D11Resource *)st, r);
            snprintf(name, sizeof name, "madmax_vr_sun_%d_%u.bin", g_sun_probe_want, slot);
            f = fopen(name, "wb");
            for (UINT a = 0; f && a < want; a++) {
                D3D11_MAPPED_SUBRESOURCE m;
                if (FAILED(real_Map(ctx, (ID3D11Resource *)st, a * d.MipLevels, D3D11_MAP_READ, 0, &m))) { log_msg("sunprobe: slice %u unreadable", a); break; }
                if (!a) { UINT h[5] = { d.Width, d.Height, want, (UINT)d.Format, m.RowPitch }; fwrite(h, sizeof h, 1, f); }
                fwrite(m.pData, m.RowPitch, d.Height, f);
                real_Unmap(ctx, (ID3D11Resource *)st, a * d.MipLevels);
            }
            if (f) fclose(f);
            st->lpVtbl->Release(st);
        }
        dev->lpVtbl->Release(dev);
        t->lpVtbl->Release(t);
    }
    if (r) r->lpVtbl->Release(r);
}

/* Every draw of the game's own context: the sun's draw is the one whose PS b1 is the buffer the sun edit just filled. */
void sunprobe_draw(ID3D11DeviceContext *ctx) {
    ID3D11Buffer *b = NULL;
    if (!g_sun_probe_want || g_drawn == g_sun_probe_want || g_done[0] != g_sun_probe_want || !g_sun_res) return;
    ctx->lpVtbl->PSGetConstantBuffers(ctx, 1, 1, &b);
    if (b) b->lpVtbl->Release(b);
    if ((const void *)b != g_sun_res) return;
    g_drawn = g_sun_probe_want;
    log_msg("sunprobe %d: the sun's draw, frame %lu, pass %s", g_sun_probe_want, g_frame, g_pass_current >= 0 ? pass_name(g_pass_current) : "-");
    keep_texture(ctx, 14);
    keep_texture(ctx, 0);
}
