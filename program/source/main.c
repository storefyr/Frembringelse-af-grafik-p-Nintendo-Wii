#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <malloc.h>
#include <gccore.h>
#include <ogc/gx.h>
#include <ogc/gu.h>
#include <wiiuse/wpad.h>

#define TEXTURE_SIZE 128
#define GX_FIFO_SIZE (256 * 1024)

static void *xfb = NULL;
static GXRModeObj *rmode = NULL;
static void *gp_fifo = NULL;

static u8 texture_near_linear[TEXTURE_SIZE * TEXTURE_SIZE * 4] __attribute__((aligned(32)));
static u8 texture_far_linear[TEXTURE_SIZE * TEXTURE_SIZE * 4] __attribute__((aligned(32)));
static u8 texture_near[TEXTURE_SIZE * TEXTURE_SIZE * 4] __attribute__((aligned(32)));
static u8 texture_far[TEXTURE_SIZE * TEXTURE_SIZE * 4] __attribute__((aligned(32)));
static GXTexObj tex_obj_near;
static GXTexObj tex_obj_far;

static void linear_to_tiled(const u8 *src, u8 *dst, int width, int height)
{
	for (int ty = 0; ty < height / 4; ty++) {
		for (int tx = 0; tx < width / 4; tx++) {
			for (int py = 0; py < 4; py++) {
				for (int px = 0; px < 4; px++) {
					int src_idx = ((ty * 4 + py) * width + (tx * 4 + px)) * 4;
					int dst_idx = ((ty * (width / 4) + tx) * 16 + py * 4 + px) * 4;
					dst[dst_idx] = src[src_idx + 3];
					dst[dst_idx + 1] = src[src_idx];
					dst[dst_idx + 2] = src[src_idx + 1];
					dst[dst_idx + 3] = src[src_idx + 2];
				}
			}
		}
	}
	DCFlushRange(dst, width * height * 4);
}

static void generate_texture_near(void)
{
	for (int y = 0; y < TEXTURE_SIZE; y++) {
		for (int x = 0; x < TEXTURE_SIZE; x++) {
			int offset = (y * TEXTURE_SIZE + x) * 4;
			int checker = ((x / 16) + (y / 16)) % 2;
			if (checker) {
				texture_near_linear[offset] = 230;
				texture_near_linear[offset + 1] = 50;
				texture_near_linear[offset + 2] = 50;
				texture_near_linear[offset + 3] = 255;
			} else {
				texture_near_linear[offset] = 255;
				texture_near_linear[offset + 1] = 220;
				texture_near_linear[offset + 2] = 220;
				texture_near_linear[offset + 3] = 255;
			}
		}
	}
	linear_to_tiled(texture_near_linear, texture_near, TEXTURE_SIZE, TEXTURE_SIZE);
}

static void generate_texture_far(void)
{
	for (int y = 0; y < TEXTURE_SIZE; y++) {
		for (int x = 0; x < TEXTURE_SIZE; x++) {
			int offset = (y * TEXTURE_SIZE + x) * 4;
			texture_far_linear[offset] = (u8)(x * 2);
			texture_far_linear[offset + 1] = (u8)(y * 2);
			texture_far_linear[offset + 2] = 180;
			texture_far_linear[offset + 3] = 255;
		}
	}
	linear_to_tiled(texture_far_linear, texture_far, TEXTURE_SIZE, TEXTURE_SIZE);
}

static void draw_cube(f32 cx, f32 cy, f32 cz, f32 s)
{
	f32 x0 = cx - s;
	f32 x1 = cx + s;
	f32 y0 = cy - s;
	f32 y1 = cy + s;
	f32 z0 = cz - s;
	f32 z1 = cz + s;

	GX_Begin(GX_QUADS, GX_VTXFMT0, 24);

	GX_Position3f32(x0, y0, z1);
	GX_TexCoord2f32(0.0f, 0.0f);
	GX_Position3f32(x1, y0, z1);
	GX_TexCoord2f32(1.0f, 0.0f);
	GX_Position3f32(x1, y1, z1);
	GX_TexCoord2f32(1.0f, 1.0f);
	GX_Position3f32(x0, y1, z1);
	GX_TexCoord2f32(0.0f, 1.0f);

	GX_Position3f32(x1, y0, z0);
	GX_TexCoord2f32(0.0f, 0.0f);
	GX_Position3f32(x0, y0, z0);
	GX_TexCoord2f32(1.0f, 0.0f);
	GX_Position3f32(x0, y1, z0);
	GX_TexCoord2f32(1.0f, 1.0f);
	GX_Position3f32(x1, y1, z0);
	GX_TexCoord2f32(0.0f, 1.0f);

	GX_Position3f32(x0, y1, z1);
	GX_TexCoord2f32(0.0f, 0.0f);
	GX_Position3f32(x1, y1, z1);
	GX_TexCoord2f32(1.0f, 0.0f);
	GX_Position3f32(x1, y1, z0);
	GX_TexCoord2f32(1.0f, 1.0f);
	GX_Position3f32(x0, y1, z0);
	GX_TexCoord2f32(0.0f, 1.0f);

	GX_Position3f32(x0, y0, z0);
	GX_TexCoord2f32(0.0f, 0.0f);
	GX_Position3f32(x1, y0, z0);
	GX_TexCoord2f32(1.0f, 0.0f);
	GX_Position3f32(x1, y0, z1);
	GX_TexCoord2f32(1.0f, 1.0f);
	GX_Position3f32(x0, y0, z1);
	GX_TexCoord2f32(0.0f, 1.0f);

	GX_Position3f32(x1, y0, z1);
	GX_TexCoord2f32(0.0f, 0.0f);
	GX_Position3f32(x1, y0, z0);
	GX_TexCoord2f32(1.0f, 0.0f);
	GX_Position3f32(x1, y1, z0);
	GX_TexCoord2f32(1.0f, 1.0f);
	GX_Position3f32(x1, y1, z1);
	GX_TexCoord2f32(0.0f, 1.0f);

	GX_Position3f32(x0, y0, z0);
	GX_TexCoord2f32(0.0f, 0.0f);
	GX_Position3f32(x0, y0, z1);
	GX_TexCoord2f32(1.0f, 0.0f);
	GX_Position3f32(x0, y1, z1);
	GX_TexCoord2f32(1.0f, 1.0f);
	GX_Position3f32(x0, y1, z0);
	GX_TexCoord2f32(0.0f, 1.0f);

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

	printf("\x1b[2;0HGRAFIK PAA WII\n");
	printf("TRIN 1: VIDEO OK\n");
	printf("TRIN 2: GX INITIALISERER\n");
	VIDEO_WaitVSync();

	gp_fifo = memalign(32, GX_FIFO_SIZE);
	memset(gp_fifo, 0, GX_FIFO_SIZE);
	GX_Init(gp_fifo, GX_FIFO_SIZE);

	GXColor background = {20, 20, 40, 255};
	GX_SetCopyClear(background, GX_MAX_Z24);

	GX_SetViewport(0.0f, 0.0f, rmode->fbWidth, rmode->efbHeight, 0.0f, 1.0f);
	GX_SetScissor(0, 0, rmode->fbWidth, rmode->efbHeight);

	GX_SetDispCopySrc(0, 0, rmode->fbWidth, rmode->efbHeight);
	GX_SetDispCopyDst(rmode->fbWidth, rmode->xfbHeight);
	f32 yscale = GX_GetYScaleFactor(rmode->efbHeight, rmode->xfbHeight);
	GX_SetDispCopyYScale(yscale);

	Mtx44 perspective;
	guPerspective(perspective, 60.0f,
		(f32)rmode->fbWidth / (f32)rmode->efbHeight, 0.1f, 100.0f);
	GX_LoadProjectionMtx(perspective, GX_PERSPECTIVE);

	GX_SetZMode(GX_TRUE, GX_LEQUAL, GX_TRUE);
	GX_SetZCompLoc(GX_TRUE);
	GX_SetCullMode(GX_CULL_NONE);

	GX_ClearVtxDesc();
	GX_SetVtxDesc(GX_VA_POS, GX_DIRECT);
	GX_SetVtxDesc(GX_VA_TEX0, GX_DIRECT);

	GX_SetVtxAttrFmt(GX_VTXFMT0, GX_VA_POS, GX_POS_XYZ, GX_F32, 0);
	GX_SetVtxAttrFmt(GX_VTXFMT0, GX_VA_TEX0, GX_TEX_ST, GX_F32, 0);

	GX_SetNumChans(1);
	GX_SetNumTexGens(1);
	GX_SetTexCoordGen(GX_TEXCOORD0, GX_TG_MTX2x4, GX_TG_TEX0, GX_IDENTITY);

	GX_SetNumTevStages(1);
	GX_SetTevOp(GX_TEVSTAGE0, GX_REPLACE);
	GX_SetTevOrder(GX_TEVSTAGE0, GX_TEXCOORD0, GX_TEXMAP0, GX_COLORNULL);

	generate_texture_near();
	generate_texture_far();

	GX_InitTexObj(&tex_obj_near, texture_near, TEXTURE_SIZE, TEXTURE_SIZE,
		GX_TF_RGBA8, GX_CLAMP, GX_CLAMP, GX_FALSE);
	GX_InitTexObj(&tex_obj_far, texture_far, TEXTURE_SIZE, TEXTURE_SIZE,
		GX_TF_RGBA8, GX_CLAMP, GX_CLAMP, GX_FALSE);

	Mtx modelview;
	guMtxIdentity(modelview);
	GX_LoadPosMtxImm(modelview, GX_PNMTX0);
	GX_SetCurrentMtx(GX_PNMTX0);

	printf("\x1b[4;0HTRIN 2: GX OK\n");
	printf("TRIN 3: RENDERER KUBER\n");
	printf("Tryk HOME for at afslutte\n");
	VIDEO_WaitVSync();

	for (int delay = 0; delay < 100; delay++)
		VIDEO_WaitVSync();

	while (SYS_MainLoop()) {
		WPAD_ScanPads();
		u32 pressed = WPAD_ButtonsDown(0);

		if (pressed & WPAD_BUTTON_HOME)
			exit(0);

		GX_LoadTexObj(&tex_obj_far, GX_TEXMAP0);
		draw_cube(0.4f, 0.0f, -4.0f, 1.0f);

		GX_LoadTexObj(&tex_obj_near, GX_TEXMAP0);
		draw_cube(-0.4f, 0.0f, -2.0f, 1.0f);

		GX_DrawDone();
		GX_CopyDisp(xfb, GX_TRUE);
		GX_Flush();

		VIDEO_WaitVSync();
	}

	return 0;
}
