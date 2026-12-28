/* The probe on a WARP device: does it name shaders, see BACK / own texture / "reads", the blend, flat or not, and leak nothing? */
#include "cbfp_internal.h"
#include <dxgi1_2.h>
#include <stdarg.h>
HRESULT (STDMETHODCALLTYPE *real_Map)(ID3D11DeviceContext *, ID3D11Resource *, UINT, D3D11_MAP, UINT, D3D11_MAPPED_SUBRESOURCE *);
void (STDMETHODCALLTYPE *real_Unmap)(ID3D11DeviceContext *, ID3D11Resource *, UINT);
ID3D11DeviceContext *g_draw_immediate; __thread int g_pass_current = -1;
const char *pass_name(int i) { return i == 0 ? "gui" : i == 1 ? "comp_pg" : "?"; }
int is_flat_matrix(const float *m) { return m[3] == 0 && m[7] == 0 && m[11] == 0; }
static char g_log[65536];
void log_msg(const char *f, ...) { va_list a; size_t n = strlen(g_log); va_start(a, f); vsnprintf(g_log + n, sizeof g_log - n - 2, f, a); va_end(a); strcat(g_log, "\n"); }
#include "cbfp_hudprobe.c"
static int fails; static void ck(int c, const char *w) { printf("  [%s] %s\n", c ? "PASS" : "FAIL", w); fails += !c; }
static void *load(const char *d, const char *n, SIZE_T *z) { char p[600]; FILE *f; void *b = malloc(200000); snprintf(p, sizeof p, "%s/%s.bin", d, n); f = fopen(p, "rb"); if (!f) { printf("no %s\n", p); exit(2); } *z = fread(b, 1, 200000, f); fclose(f); return b; }
static ULONG refs(void *u) { ((IUnknown *)u)->lpVtbl->AddRef((IUnknown *)u); return ((IUnknown *)u)->lpVtbl->Release((IUnknown *)u); }
int main(int c, char **v) {
    ID3D11Device *dev = NULL; ID3D11DeviceContext *ctx = NULL; IDXGIDevice *xd; IDXGIAdapter *ad; IDXGIFactory2 *fac; IDXGISwapChain1 *sc = NULL; SIZE_T z; void *b;
    ID3D11PixelShader *gui, *comp, *decal; ID3D11VertexShader *vs; ID3D11Texture2D *bb, *tex, *dt; ID3D11RenderTargetView *rb, *rt; ID3D11ShaderResourceView *sv; ID3D11DepthStencilView *dv;
    ID3D11Buffer *flat, *persp, *col, *typ; ID3D11BlendState *bl; ULONG r0[8], r1[8]; int i; float M[24] = {0};
    DXGI_SWAP_CHAIN_DESC1 sd = {0}; D3D11_TEXTURE2D_DESC td = {0}; D3D11_BUFFER_DESC bd = {0}; D3D11_SUBRESOURCE_DATA in = {0}; D3D11_BLEND_DESC bld = {0}; D3D11_VIEWPORT vp = {0, 0, 1280, 720, 0, 1};
    if (c < 2 || FAILED(D3D11CreateDevice(NULL, D3D_DRIVER_TYPE_WARP, NULL, 0, NULL, 0, D3D11_SDK_VERSION, &dev, NULL, &ctx))) return 2;
    real_Map = ctx->lpVtbl->Map; real_Unmap = ctx->lpVtbl->Unmap; g_draw_immediate = ctx;
    ID3D11Device_QueryInterface(dev, &IID_IDXGIDevice, (void **)&xd); IDXGIDevice_GetAdapter(xd, &ad); IDXGIAdapter_GetParent(ad, &IID_IDXGIFactory2, (void **)&fac);
    sd.Width = 1280; sd.Height = 720; sd.Format = DXGI_FORMAT_R8G8B8A8_UNORM; sd.SampleDesc.Count = 1; sd.BufferUsage = DXGI_USAGE_RENDER_TARGET_OUTPUT; sd.BufferCount = 2; sd.SwapEffect = DXGI_SWAP_EFFECT_FLIP_SEQUENTIAL;
    if (FAILED(IDXGIFactory2_CreateSwapChainForComposition(fac, (IUnknown *)dev, &sd, NULL, &sc))) { printf("no swapchain\n"); return 2; }
    IDXGISwapChain1_GetBuffer(sc, 0, &IID_ID3D11Texture2D, (void **)&bb); ID3D11Device_CreateRenderTargetView(dev, (ID3D11Resource *)bb, NULL, &rb);
#define PS(n, o) b = load(v[1], n, &z); if (FAILED(ID3D11Device_CreatePixelShader(dev, b, z, NULL, &o))) return 3; hudp_on_create(b, z, o)
    PS("ps_gui", gui); PS("ps_comp_pg", comp); PS("ps_decal", decal);
    b = load(v[1], "vs_gui", &z); ID3D11Device_CreateVertexShader(dev, b, z, NULL, &vs);
    td.Width = td.Height = 256; td.MipLevels = td.ArraySize = 1; td.Format = DXGI_FORMAT_R8G8B8A8_UNORM; td.SampleDesc.Count = 1; td.BindFlags = D3D11_BIND_RENDER_TARGET | D3D11_BIND_SHADER_RESOURCE;
    ID3D11Device_CreateTexture2D(dev, &td, NULL, &tex); ID3D11Device_CreateRenderTargetView(dev, (ID3D11Resource *)tex, NULL, &rt); ID3D11Device_CreateShaderResourceView(dev, (ID3D11Resource *)tex, NULL, &sv);
    td.Width = 1280; td.Height = 720; td.Format = DXGI_FORMAT_D24_UNORM_S8_UINT; td.BindFlags = D3D11_BIND_DEPTH_STENCIL; ID3D11Device_CreateTexture2D(dev, &td, NULL, &dt); ID3D11Device_CreateDepthStencilView(dev, (ID3D11Resource *)dt, NULL, &dv);
    bd.ByteWidth = 96; bd.BindFlags = D3D11_BIND_CONSTANT_BUFFER; in.pSysMem = M;
    M[0] = 0.25f; M[5] = 0.5f; M[12] = -0.75f; M[13] = 0.625f; M[15] = 1; ID3D11Device_CreateBuffer(dev, &bd, &in, &flat); M[11] = 1; ID3D11Device_CreateBuffer(dev, &bd, &in, &persp);
    memset(M, 0, sizeof M); M[0] = 1; M[3] = 0.5f; M[4] = 2.2f; bd.ByteWidth = 16; ID3D11Device_CreateBuffer(dev, &bd, &in, &col); bd.ByteWidth = 32; ID3D11Device_CreateBuffer(dev, &bd, &in, &typ);
    bld.RenderTarget[0].BlendEnable = 1; bld.RenderTarget[0].SrcBlend = D3D11_BLEND_SRC_ALPHA; bld.RenderTarget[0].DestBlend = D3D11_BLEND_INV_SRC_ALPHA; bld.RenderTarget[0].BlendOp = bld.RenderTarget[0].BlendOpAlpha = D3D11_BLEND_OP_ADD; bld.RenderTarget[0].SrcBlendAlpha = D3D11_BLEND_ZERO; bld.RenderTarget[0].DestBlendAlpha = D3D11_BLEND_ONE; bld.RenderTarget[0].RenderTargetWriteMask = 7;
    ID3D11Device_CreateBlendState(dev, &bld, &bl); ID3D11DeviceContext_RSSetViewports(ctx, 1, &vp); ID3D11DeviceContext_VSSetShader(ctx, vs, NULL, 0);
    ID3D11DeviceContext_PSSetConstantBuffers(ctx, 1, 1, &col); ID3D11DeviceContext_PSSetConstantBuffers(ctx, 2, 1, &typ);
    void *ob[8] = { gui, comp, rb, rt, dv, bl, flat, sv };
    hudp_draw(ctx, 1); ck(!g_log[0], "off: nothing is written");
    for (i = 0; i < 8; i++) r0[i] = refs(ob[i]);
    hudp_poll_text("play\r\n", 1000); hudp_present((IDXGISwapChain *)sc, 41); ck(g_hudp_live == 1, "a new word: the next frame is listed");
    /* 1 a perspective scene draw with depth, 2 three gui draws into a texture, 3 the tone map on the back buffer, 4 two gui draws on it, one reading the texture */
    ID3D11DeviceContext_OMSetRenderTargets(ctx, 1, &rb, dv); ID3D11DeviceContext_VSSetConstantBuffers(ctx, 1, 1, &persp); ID3D11DeviceContext_PSSetShader(ctx, decal, NULL, 0); g_pass_current = -1; hudp_draw(ctx, 2);
    ID3D11DeviceContext_OMSetRenderTargets(ctx, 1, &rt, NULL); ID3D11DeviceContext_OMSetBlendState(ctx, bl, NULL, ~0u); ID3D11DeviceContext_VSSetConstantBuffers(ctx, 1, 1, &flat); ID3D11DeviceContext_PSSetShader(ctx, gui, NULL, 0); g_pass_current = 0; for (i = 0; i < 3; i++) hudp_draw(ctx, 1);
    ID3D11DeviceContext_OMSetRenderTargets(ctx, 1, &rb, NULL); ID3D11DeviceContext_OMSetBlendState(ctx, NULL, NULL, ~0u); ID3D11DeviceContext_PSSetShader(ctx, comp, NULL, 0); g_pass_current = 1; hudp_draw(ctx, 1);
    ID3D11DeviceContext_OMSetBlendState(ctx, bl, NULL, ~0u); ID3D11DeviceContext_PSSetShader(ctx, gui, NULL, 0); g_pass_current = 0; hudp_draw(ctx, 2); ID3D11DeviceContext_PSSetShaderResources(ctx, 0, 1, &sv); hudp_draw(ctx, 2);
    { ID3D11RenderTargetView *n = NULL; ID3D11ShaderResourceView *s = NULL; ID3D11DeviceContext_PSSetShaderResources(ctx, 0, 1, &s); ID3D11DeviceContext_OMSetRenderTargets(ctx, 1, &n, NULL); ID3D11DeviceContext_OMSetBlendState(ctx, NULL, NULL, ~0u); }
    ID3D11DeviceContext_PSSetShader(ctx, NULL, NULL, 0); { ID3D11Buffer *n = NULL; ID3D11DeviceContext_VSSetConstantBuffers(ctx, 1, 1, &n); }
    hudp_present((IDXGISwapChain *)sc, 42); printf("%s", g_log); ck(g_hudp_live == 0, "one frame only");
    for (i = 0; i < 8; i++) { r1[i] = refs(ob[i]); if (r1[i] != r0[i]) printf("   object %d: %lu -> %lu\n", i, r0[i], r1[i]); }
    ck(!memcmp(r0, r1, sizeof r0), "no reference is kept on anything of the game's");
    ck(strstr(g_log, "0-0 x1 m2 ps:") && strstr(g_log, "bound test"), "an unknown scene shader by its number, depth on");
    ck(strstr(g_log, "1-3 x3 m1 gui rt=tex") != NULL, "three gui draws into a texture of their own: one line");
    ck(strstr(g_log, "4-4 x1 m1 comp_pg rt=BACK") != NULL, "the tone map lands on the back buffer");
    ck(strstr(g_log, "5-5 x1 m2 gui rt=BACK") && strstr(g_log, "6-6 x1 m2 gui rt=BACK") && strstr(g_log, " reads t0 "), "gui on the back buffer; the one that samples the earlier texture says so");
    ck(strstr(g_log, "flat at -0.750 0.625 scale 0.2500 0.5000 | c0 1.00 0.00 0.00 0.50 gamma 2.200") != NULL, "matrix, colour and gamma read back");
    ck(strstr(g_log, "blend 1 5/6 op1 a 1/2 op1 mask 7") != NULL, "the blend, alpha part and write mask");
    g_log[0] = 0; hudp_poll_text("play\n", 2000); hudp_present((IDXGISwapChain *)sc, 43); ck(!g_hudp_live, "the same word again: nothing"); hudp_poll_text("map\n", 3000); hudp_present((IDXGISwapChain *)sc, 44); ck(g_hudp_live, "another word: once more"); hudp_present((IDXGISwapChain *)sc, 45);
    hudp_poll_text("auto 5\n", 10000); hudp_present((IDXGISwapChain *)sc, 46); i = g_hudp_live; hudp_present((IDXGISwapChain *)sc, 47); hudp_poll_text("auto 5\n", 12000); hudp_present((IDXGISwapChain *)sc, 48); ck(i && !g_hudp_live, "auto 5: now, not after 2 s"); hudp_poll_text("auto 5\n", 15100); hudp_present((IDXGISwapChain *)sc, 49); ck(g_hudp_live, "and again after 5 s");
    hudp_present((IDXGISwapChain *)sc, 50); hudp_poll_text(NULL, 16000); hudp_poll_text("play\n", 17000); ck(g_hudp_ask, "file taken away and put back: the word counts as new");
    printf("%s (%d failed)\n", fails ? "FAILED" : "PASSED", fails); return fails != 0;
}
