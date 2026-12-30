#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <malloc.h>
#include <gccore.h>
#include <ogc/gx.h>
#include <ogc/gu.h>
#include <wiiuse/wpad.h>

#define GX_FIFO_SIZE (256 * 1024)

static void *xfb = NULL;
static GXRModeObj *rmode = NULL;
static void *gp_fifo = NULL;

static void draw_cube(f32 cx, f32 cy, f32 cz, f32 s, f32 r, f32 g, f32 b)
{
	f32 x0 = cx - s;
	f32 x1 = cx + s;
	f32 y0 = cy - s;
	f32 y1 = cy + s;
	f32 z0 = cz - s;
	f32 z1 = cz + s;

	GX_Begin(GX_QUADS, GX_VTXFMT0, 24);

	GX_Position3f32(x0, y0, z1); GX_Color3f32(r, g, b);
	GX_Position3f32(x1, y0, z1); GX_Color3f32(r, g, b);
	GX_Position3f32(x1, y1, z1); GX_Color3f32(r, g, b);
	GX_Position3f32(x0, y1, z1); GX_Color3f32(r, g, b);

	GX_Position3f32(x1, y0, z0); GX_Color3f32(r, g, b);
	GX_Position3f32(x0, y0, z0); GX_Color3f32(r, g, b);
	GX_Position3f32(x0, y1, z0); GX_Color3f32(r, g, b);
	GX_Position3f32(x1, y1, z0); GX_Color3f32(r, g, b);

	GX_Position3f32(x0, y1, z1); GX_Color3f32(r, g, b);
	GX_Position3f32(x1, y1, z1); GX_Color3f32(r, g, b);
	GX_Position3f32(x1, y1, z0); GX_Color3f32(r, g, b);
	GX_Position3f32(x0, y1, z0); GX_Color3f32(r, g, b);

	GX_Position3f32(x0, y0, z0); GX_Color3f32(r, g, b);
	GX_Position3f32(x1, y0, z0); GX_Color3f32(r, g, b);
	GX_Position3f32(x1, y0, z1); GX_Color3f32(r, g, b);
	GX_Position3f32(x0, y0, z1); GX_Color3f32(r, g, b);

	GX_Position3f32(x1, y0, z1); GX_Color3f32(r, g, b);
	GX_Position3f32(x1, y0, z0); GX_Color3f32(r, g, b);
	GX_Position3f32(x1, y1, z0); GX_Color3f32(r, g, b);
	GX_Position3f32(x1, y1, z1); GX_Color3f32(r, g, b);

	GX_Position3f32(x0, y0, z0); GX_Color3f32(r, g, b);
	GX_Position3f32(x0, y0, z1); GX_Color3f32(r, g, b);
	GX_Position3f32(x0, y1, z1); GX_Color3f32(r, g, b);
	GX_Position3f32(x0, y1, z0); GX_Color3f32(r, g, b);

	GX_End();
}

int main(void)
{
	VIDEO_Init();
	WPAD_Init();

	rmode = &TVPal576IntDfScale;
	xfb = MEM_K0_TO_K1(SYS_AllocateFramebuffer(rmode));

	console_init(xfb, 20, 20, rmode->fbWidth, rmode->xfbHeight,
		rmode->fbWidth * VI_DISPLAY_PIX_SZ);

	VIDEO_Configure(rmode);
	VIDEO_SetNextFramebuffer(xfb);
	VIDEO_SetBlack(FALSE);
	VIDEO_Flush();
	VIDEO_WaitVSync();
	if (rmode->viTVMode & VI_NON_INTERLACE)
		VIDEO_WaitVSync();

	printf("\x1b[2;0HGRAFIK DIAGNOSE\n");
	printf("fbWidth=%u efbHeight=%u xfbHeight=%u\n",
		rmode->fbWidth, rmode->efbHeight, rmode->xfbHeight);
	printf("viWidth=%u viHeight=%u xfbMode=%lu\n",
		rmode->viWidth, rmode->viHeight, (unsigned long)rmode->xfbMode);
	printf("aa=%u field=%u\n", rmode->aa, rmode->field_rendering);
	f32 yscale = GX_GetYScaleFactor(rmode->efbHeight, rmode->xfbHeight);
	printf("yscale=%.4f\n", yscale);
	printf("TRIN 1: VIDEO OK\n");
	VIDEO_WaitVSync();

	gp_fifo = memalign(32, GX_FIFO_SIZE);
	memset(gp_fifo, 0, GX_FIFO_SIZE);
	GX_Init(gp_fifo, GX_FIFO_SIZE);

	GXColor background = {20, 20, 40, 255};
	GX_SetCopyClear(background, GX_MAX_Z24);

	GX_SetViewport(0.0f, 0.0f, rmode->fbWidth, rmode->efbHeight, 0.0f, 1.0f);
	GX_SetScissor(0, 0, rmode->fbWidth, rmode->efbHeight);

	GX_SetDispCopyYScale(yscale);
	GX_SetCopyFilter(rmode->aa, rmode->sample_pattern, GX_TRUE, rmode->vfilter);

	Mtx44 perspective;
	guPerspective(perspective, 60.0f,
		(f32)rmode->fbWidth / (f32)rmode->efbHeight, 0.1f, 100.0f);
	GX_LoadProjectionMtx(perspective, GX_PERSPECTIVE);

	GX_SetZMode(GX_TRUE, GX_LEQUAL, GX_TRUE);
	GX_SetZCompLoc(GX_TRUE);
	GX_SetCullMode(GX_CULL_NONE);

	GX_ClearVtxDesc();
	GX_SetVtxDesc(GX_VA_POS, GX_DIRECT);
	GX_SetVtxDesc(GX_VA_CLR0, GX_DIRECT);

	GX_SetVtxAttrFmt(GX_VTXFMT0, GX_VA_POS, GX_POS_XYZ, GX_F32, 0);
	GX_SetVtxAttrFmt(GX_VTXFMT0, GX_VA_CLR0, GX_CLR_RGB, GX_RGBA8, 0);

	GX_SetNumChans(1);
	GX_SetNumTevStages(1);
	GX_SetTevOp(GX_TEVSTAGE0, GX_PASSCLR);
	GX_SetTevOrder(GX_TEVSTAGE0, GX_TEXCOORDNULL, GX_TEXMAPNULL, GX_COLOR0A0);

	printf("TRIN 2: GX OK - KUBER UDEN TEKSTUR\n");
	printf("Gron kube=fjern Rod kube=naer\n");
	printf("Tryk HOME for at afslutte\n");
	VIDEO_WaitVSync();

	for (int delay = 0; delay < 200; delay++)
		VIDEO_WaitVSync();

	while (SYS_MainLoop()) {
		WPAD_ScanPads();
		u32 pressed = WPAD_ButtonsDown(0);

		if (pressed & WPAD_BUTTON_HOME)
			exit(0);

		Mtx modelview;
		guMtxIdentity(modelview);
		GX_LoadPosMtxImm(modelview, GX_PNMTX0);
		GX_SetCurrentMtx(GX_PNMTX0);

		draw_cube(0.4f, 0.0f, -4.0f, 1.0f, 0.2f, 1.0f, 0.2f);
		draw_cube(-0.4f, 0.0f, -2.0f, 1.0f, 1.0f, 0.2f, 0.2f);

		GX_DrawDone();
		GX_CopyDisp(xfb, GX_TRUE);
		GX_Flush();

		VIDEO_WaitVSync();
	}

	return 0;
}
