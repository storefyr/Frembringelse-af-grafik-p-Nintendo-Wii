#!/usr/bin/env python3
import os
import tempfile
from pathlib import Path

from kontroller_loaderrettelse import ROOT, prepare_sources, run

PPC_GUI_STUB = r'''#ifndef LIBWIIGUI_H
#define LIBWIIGUI_H
#include <gccore.h>
#include <malloc.h>
#include <stdlib.h>
#include <string.h>
#include <wchar.h>
#include <vector>
#include <math.h>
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
#endif
'''


def main():
    compiler = Path(os.environ.get(
        "LOADER_PPC_CXX",
        str(ROOT / ".bygning/vaerktoejer/devkitPPC/bin/powerpc-eabi-g++"),
    ))
    include = Path(os.environ.get(
        "LOADER_LIBOGC_INCLUDE",
        str(ROOT / ".bygning/vaerktoejer/libogc/include"),
    ))
    if not compiler.is_file():
        raise RuntimeError(f"Oversætteren fra devkitPPC mangler: {compiler}")
    if not include.is_dir():
        raise RuntimeError(f"Headere fra libogc mangler: {include}")
    with tempfile.TemporaryDirectory(prefix="loader-rettelse-ppc-") as temporary:
        base = Path(temporary)
        cpp_path = prepare_sources(base)
        stubs = base / "stubs"
        stubs.mkdir()
        (stubs / "gui.h").write_text(PPC_GUI_STUB, encoding="utf-8")
        run([
            str(compiler),
            "-std=c++11", "-mcpu=750", "-meabi", "-mhard-float", "-DHW_RVL",
            "-Wall", "-Wextra", "-Werror", "-Wno-unused-parameter",
            "-fsyntax-only", "-I", str(stubs), "-I", str(include),
            "-I", str(cpp_path.parent), str(cpp_path),
        ])
    print("Loaderpatch devkitPPC: KLAR")
    print(f"Oversætter: {compiler.name}")
    print("Faktiske headere fra libogc 3.0.4: OK")
    print("Fuld loaderbygning og fysisk gittervisning: IKKE KONTROLLERET")


if __name__ == "__main__":
    main()
