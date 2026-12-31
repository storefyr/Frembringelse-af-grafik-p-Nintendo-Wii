#!/usr/bin/env python3
import hashlib
import os
import re
import shlex
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMIT = "e25c4f3501ed957b7db73f79c51fdf00715ab2e2"
PATCH = ROOT / "tredjepart" / "usbloadergx-gui-image-async.patch"
PATCH_SHA256 = "d2acb6bcd0116a706a1d5d37963877d5a21fa55590d91a088672d3afe95b9a4a"
FILES = {
    "source/GUI/gui_image_async.cpp": (
        "2f88c066e3b468bbf6e2afc0f9ccb5074c8dd68e61d88200de56f223d895c614",
        "f88889f614325ee5d3cb268778d7baebcdc7300cf5e97b97eacd1177ff707f06",
    ),
    "source/GUI/gui_image_async.h": (
        "d3853f3da030cfe9f28d5afe6a83d9a13cce1ae644cf31d2f14d694d0635cf2d",
        "e04fec49963f006366f45a648af39569e86b56c567517fdd1f3401ee2d64f7a9",
    ),
}
GUI_STUB = r'''#ifndef LIBWIIGUI_H
#define LIBWIIGUI_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
typedef uint8_t u8;
typedef uint32_t u32;
typedef int32_t s32;
typedef u32 lwp_t;
typedef u32 mutex_t;
#define LWP_THREAD_NULL 0xffffffffu
#define LWP_MUTEX_NULL 0xffffffffu
class GuiImageData
{
public:
	GuiImageData(char *);
	void * GetImage();
	u32 GetWidth();
	u32 GetHeight();
};
class GuiImage
{
public:
	GuiImage(GuiImageData *);
	virtual ~GuiImage();
	u32 width;
	u32 height;
	void * image;
};
extern "C" {
s32 LWP_MutexInit(mutex_t *, bool);
s32 LWP_MutexLock(mutex_t);
s32 LWP_MutexUnlock(mutex_t);
s32 LWP_CreateThread(lwp_t *, void * (*)(void *), void *, void *, u32, u8);
}
#endif
'''
COND_STUB = r'''#ifndef __COND_H__
#define __COND_H__
typedef u32 cond_t;
#define LWP_COND_NULL 0xffffffffu
#ifdef __cplusplus
extern "C" {
#endif
s32 LWP_CondInit(cond_t *);
s32 LWP_CondWait(cond_t, mutex_t);
s32 LWP_CondSignal(cond_t);
s32 LWP_CondBroadcast(cond_t);
#ifdef __cplusplus
}
#endif
#endif
'''


def run(command, cwd=ROOT):
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(
            f"Kommando fejlede ({result.returncode}): {' '.join(map(str, command))}\n"
            f"{result.stdout}{result.stderr}"
        )
    return result


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def without_comments(text):
    return re.sub(r"/\*.*?\*/|//[^\n]*", "", text, flags=re.DOTALL)


def main():
    if sha256(PATCH) != PATCH_SHA256:
        raise RuntimeError("Loaderrettelsens SHA256 er ændret uden opdateret kontrolpin")
    with tempfile.TemporaryDirectory(prefix="loader-rettelse-") as temporary:
        base = Path(temporary)
        for relative, (original_hash, _) in FILES.items():
            destination = base / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            url = f"https://raw.githubusercontent.com/wiidev/usbloadergx/{COMMIT}/{relative}"
            run(["curl", "-fsSL", url, "-o", str(destination)])
            if sha256(destination) != original_hash:
                raise RuntimeError(f"Uventet originalkilde: {relative}")
        run(["git", "apply", "--check", str(PATCH)], cwd=base)
        run(["git", "apply", str(PATCH)], cwd=base)
        for relative, (_, patched_hash) in FILES.items():
            if sha256(base / relative) != patched_hash:
                raise RuntimeError(f"Uventet rettet kilde: {relative}")
        cpp = (base / "source/GUI/gui_image_async.cpp").read_text(encoding="utf-8")
        header = (base / "source/GUI/gui_image_async.h").read_text(encoding="utf-8")
        active = without_comments(cpp)
        required = [
            "cond_t GuiImageAsync::QueueCondition = LWP_COND_NULL;",
            "LWP_CondSignal(QueueCondition);",
            "while(List.empty() && !CloseThread)",
            "LWP_CondWait(QueueCondition, ListLock);",
            "const bool in_use = InUse == this;",
            "LWP_CondInit(&QueueCondition);",
            "List.erase(List.begin());\n\t\tLWP_MutexUnlock(ListLock);\n\n\t\tif(InUse)",
            "LWP_MutexLock(ListLock);\n\t\tInUse = NULL;",
        ]
        for text in required:
            if text not in active:
                raise RuntimeError(f"Loaderrettelsen mangler synkroniseringskoblingen: {text}")
        for text in ["ThreadSleep", "LWP_SuspendThread", "LWP_ResumeThread"]:
            if text in active:
                raise RuntimeError(f"Den gamle suspensionsmekanisme er stadig aktiv: {text}")
        if "static cond_t QueueCondition;" not in header or "ThreadSleep" in header:
            raise RuntimeError("Loaderheaderen har ikke den forventede betingelsesvariabel")
        stubs = base / "stubs"
        (stubs / "ogc").mkdir(parents=True)
        (stubs / "gui.h").write_text(GUI_STUB, encoding="utf-8")
        (stubs / "ogc/cond.h").write_text(COND_STUB, encoding="utf-8")
        compiler = shlex.split(os.environ.get("CXX", "c++"))
        run(compiler + [
            "-std=c++11", "-Wall", "-Wextra", "-Werror", "-Wno-unused-parameter",
            "-fsyntax-only", "-I", str(stubs), "-I", str(base / "source/GUI"),
            str(base / "source/GUI/gui_image_async.cpp"),
        ])
    print("Loaderpatch: KLAR")
    print(f"Kildecommit: {COMMIT}")
    print("Originalfiler, patchanvendelse og rettede filhashes: OK")
    print("C++syntaks med attrapper for LWP og GUI: OK")
    print("Fuld loaderbygning og fysisk gittervisning: IKKE KONTROLLERET")


if __name__ == "__main__":
    main()
