#!/usr/bin/env python3
import os
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(command, **kwargs):
    return subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True, **kwargs)


def validate_wii_wiring():
    source = (ROOT / "reaktorvagt" / "source" / "main.c").read_text(encoding="utf-8")
    game_source = (ROOT / "reaktorvagt" / "source" / "game.c").read_text(encoding="utf-8")
    motor = (ROOT / "motor" / "motor.h").read_text(encoding="utf-8")
    build = (ROOT / "scripts" / "byg_reaktorvagt.sh").read_text(encoding="utf-8")
    required = [
        "GX_SetVtxAttrFmt(GX_VTXFMT0, GX_VA_CLR0, GX_CLR_RGB, GX_RGB8, 0);",
        "IOS_OpenAsync(disc_path, 2, disc_io_callback, NULL)",
        "#define REAKTORVAGT_DISC_ID \"GRFP03\"",
        "#define REAKTORVAGT_DISC_ID \"GRFP04\"",
        "memcmp(boot_header, REAKTORVAGT_DISC_ID, 6)",
        "reaktorvagt/level.bin",
        "reaktorvagt/graphics.bin",
        "reaktorvagt/audio.bin",
        "reaktorvagt_game_advance(&game, held, pressed, elapsed);",
        "stop_camera_update(&camera, &camera_level, positions, 1u);",
        "WPAD_BUTTON_MINUS",
        "WPAD_BUTTON_PLUS",
        "PHASE_RECONNECT",
        "motor_controller_selection_advance",
        "handle_game_events(reaktorvagt_game_take_events(&game))",
        "ASND_SetVoice",
        "ASND_Is_Paused",
        "ASND_StatusVoice",
        "SND_WORKING",
        "reaktorvagt_export_write(data, size, &measurement, &metadata)",
        "fatMountSimple(\"usb\", &__io_usbstorage)",
        "__io_usbstorage.startup()",
        "__io_usbstorage.isInserted()",
        "EKSPORT FEJL: USB START",
        "EKSPORT FEJL: USB LIST",
        "EKSPORT FEJL: USB FILSYSTEM",
        "direct_usb_list",
        "diagnose_usb_absent",
        "USB DIAG VEN %d MSC %d ALL %d/%u %04X:%04X",
        "IOS_Ioctlv(fd, REAKTORVAGT_USBV0_GETDEVLIST, 2, 2, vectors)",
        "export_status_secondary",
        "wait_for_usb_list",
        "REAKTORVAGT_USB_LIST_ATTEMPTS 50u",
        "REAKTORVAGT_USB_LIST_DELAY_US 100000u",
        "USB DIAG LIST",
        "USB DIAG OPEN",
        "USB DIAG LUN",
        "USB DIAG OK",
        "USB DIAG INGEN",
        "USB_GetDeviceList",
        "REAKTORVAGT_USB_CLASS_ALL",
        "\"/dev/usb/oh1\"",
        "\"/dev/usb/msc\"",
        "USBStorage_Open",
        "USBStorage_MountLUN",
        "        diagnose_usb();",
        "2: USB DIAG  MAALING PAAGAAR",
        "rename(temporary_path, final_path)",
        "REAKTORVAGT_MAALING_BUILD_ID",
        "WPAD_BUTTON_2",
        "2: EKSPORT TIL USB",
        "PROTOTYPE_EFFECT_FIRST_VOICE 4u",
        "LYD: %s  AKTIVE %u/%u  EFFEKTER %u",
        "FORLAD OG GA IND I KONTROLPUNKTET IGEN FOR AT FYLD HELBRED",
        "motor_measurement_add",
        "motor_measurement_series_add",
        "reaktorvagt_game_cancel_pending_input",
        "load_signal_started = gettime();",
        "load_signal_started = started;",
        "completed_load_ms = diff_msec(load_signal_started, last_present_time);",
        "interval_long_ppm",
        "work_fnv1a",
        "capture_memory",
        "run_frame(frame_start)",
        "int enemy_visible = view->enemy_health > 0u;",
        "if (enemy_visible) {",
        "view.enemy_health == 0u ? \"BESEJRET\" : enemy_mode_text(view.enemy_mode)",
        "FIL MANGLER: %s",
    ]
    for text in required:
        if text not in source:
            raise RuntimeError(f"Reaktorvagt Wii-koblingen mangler: {text}")
    export = source[source.index("static void export_write_data"):source.index("static void export_measurements")]
    if not (export.index("__io_usbstorage.startup()") < export.index("wait_for_usb_list") < export.index("__io_usbstorage.isInserted()") < export.index("fatMountSimple")):
        raise RuntimeError("USB-listen skal være klar før enhedsåbning og filsystemmontering")
    diagnosis = source[source.index("static void diagnose_usb_device"):source.index("static void diagnose_usb(void)")]
    if "result = wait_for_usb_list" not in diagnosis:
        raise RuntimeError("Den tidlige diagnose skal også vente på den asynkrone enhedsliste")
    assignment = source[source.index("case PHASE_ASSIGN:"):source.index("case PHASE_RECONNECT:")]
    if assignment.index("load_signal_started = gettime();") > assignment.index("present_empty();"):
        raise RuntimeError("Kold indlæsning skal starte før indlæsningsskærmen")
    play = source[source.index("case PHASE_PLAY:"):source.index("case PHASE_ERROR:")]
    if play.index("load_signal_started = started;") > play.index("unload_scene();"):
        raise RuntimeError("Varm genindlæsning skal starte før frigivelsen")
    if "motor_segment_blocked" not in game_source or "pending_pressed" not in game_source:
        raise RuntimeError("Kamp og inddatakanter skal bruge de portable kontroller")
    if "motor_navigation_next" not in game_source:
        raise RuntimeError("Fjendens forfølgelse skal bruge rutefinding")
    if "DI_Init(" in source or "GX_RGBA8" in source:
        raise RuntimeError("Reaktorvagt må ikke genindføre de afviste disc- eller GX-formater")
    if "ASND_SetInfiniteVoice" in source:
        raise RuntimeError("Reaktorvagt må ikke afspille konstante baggrundsloops")
    if "MOTOR_MAX_CATCH_UP_STEPS 2u" not in motor:
        raise RuntimeError("Indhentningsloftet skal være to faste skridt")
    if build.count("IOS=\"53\"") != 2 or "IOS=\"58\"" in build or "--ios \"$IOS\"" not in build:
        raise RuntimeError("Standard og diagnostik skal begge bruge den klassiske IOS 53-rute")
    if "powerpc-eabi-ar\" rcsD" not in build or "powerpc-eabi-strip\" --strip-debug" not in build:
        raise RuntimeError("Kernearkivet skal være deterministisk og uden debugstier")
    if "controller_selection.o" not in build or "measurement.o" not in build or "navigation.o" not in build:
        raise RuntimeError("De nye portable moduler skal indgå i kernearkivet")


def validate_audio(path):
    data = path.read_bytes()
    magic, version, voices, rate, samples, reserved0, reserved1, reserved2 = struct.unpack_from(
        ">4s7I", data, 0
    )
    if (magic != b"SPA1" or version != 1 or voices != 16 or rate != 48000
            or samples != 4800 or (reserved0, reserved1, reserved2) != (0, 0, 0)):
        raise RuntimeError("Ugyldig Reaktorvagt-lydheader")
    stride = samples * 2
    if len(data) != 32 + voices * stride:
        raise RuntimeError("Ugyldig Reaktorvagt-lydstørrelse")
    for voice in range(voices):
        values = struct.unpack_from(f">{samples}h", data, 32 + voice * stride)
        if not any(values):
            raise RuntimeError(f"Lydstemme {voice} er stille")


def main():
    validate_wii_wiring()
    with tempfile.TemporaryDirectory(prefix="reaktorvagt-tests-") as temporary:
        base = Path(temporary)
        first = base / "first"
        second = base / "second"
        generator = [sys.executable, str(ROOT / "scripts" / "pak_reaktorvagt_data.py")]
        source = ROOT / "reaktorvagt" / "data"
        run(generator + [str(source), str(first)])
        run(generator + [str(source), str(second)])
        for name in ("level.bin", "graphics.bin", "audio.bin"):
            if (first / name).read_bytes() != (second / name).read_bytes():
                raise RuntimeError(f"Ikke-deterministisk output: {name}")
        expected = {"level.bin": 396, "graphics.bin": 80, "audio.bin": 153632}
        for name, size in expected.items():
            actual = (first / name).stat().st_size
            if actual != size:
                raise RuntimeError(f"{name}: forventede {size} byte, fik {actual}")
        validate_audio(first / "audio.bin")
        compiler = shlex.split(os.environ.get("CC", "cc"))
        executable = base / "test_reaktorvagt"
        run(compiler + [
            "-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", "-pedantic",
            "-I", str(ROOT / "motor"),
            "-I", str(ROOT / "reaktorvagt" / "source"),
            str(ROOT / "tests" / "test_reaktorvagt.c"),
            str(ROOT / "motor" / "motor.c"),
            str(ROOT / "motor" / "navigation.c"),
            str(ROOT / "motor" / "controller_selection.c"),
            str(ROOT / "motor" / "measurement.c"),
            str(ROOT / "reaktorvagt" / "source" / "game.c"),
            str(ROOT / "reaktorvagt" / "source" / "content.c"),
            str(ROOT / "reaktorvagt" / "source" / "measurement_export.c"),
            "-lm", "-o", str(executable),
        ])
        export_file = base / "c-eksport.rvm1"
        result = run([str(executable), str(first / "level.bin"), str(export_file)])
        run([
            sys.executable,
            str(ROOT / "scripts" / "valider_reaktorvagt_maaling.py"),
            str(export_file),
            "--build-id",
            "0102030405060708",
        ])
        invalid = base / "invalid"
        shutil.copytree(source, invalid)
        rules = invalid / "rules.txt"
        rules.write_text(rules.read_text(encoding="utf-8").replace("player_health 5", "player_health 0"), encoding="utf-8")
        rejected = subprocess.run(generator + [str(invalid), str(base / "invalid-output")],
            cwd=ROOT, capture_output=True, text=True)
        if rejected.returncode == 0:
            raise RuntimeError("Generatoren accepterede ugyldigt helbred")
        invalid_spawn = base / "invalid-spawn"
        shutil.copytree(source, invalid_spawn)
        level = invalid_spawn / "level.txt"
        level.write_text(level.read_text(encoding="utf-8").replace(
            "player -7.0 0.0 5.0", "player 100.0 0.0 5.0"), encoding="utf-8")
        rejected = subprocess.run(generator + [str(invalid_spawn), str(base / "invalid-spawn-output")],
            cwd=ROOT, capture_output=True, text=True)
        if rejected.returncode == 0:
            raise RuntimeError("Generatoren accepterede en startposition uden for banen")
        invalid_extreme = base / "invalid-extreme"
        shutil.copytree(source, invalid_extreme)
        rules = invalid_extreme / "rules.txt"
        rules.write_text(rules.read_text(encoding="utf-8").replace(
            "melee_range 1.8", "melee_range 1e38"), encoding="utf-8")
        rejected = subprocess.run(generator + [str(invalid_extreme), str(base / "invalid-extreme-output")],
            cwd=ROOT, capture_output=True, text=True)
        if rejected.returncode == 0:
            raise RuntimeError("Generatoren accepterede en ekstrem angrebsafstand")
        run([sys.executable, str(ROOT / "tests" / "test_reaktorvagt_destination.py")])
        run([sys.executable, str(ROOT / "tests" / "test_reaktorvagt_export.py")])
        run([sys.executable, str(ROOT / "tests" / "test_reaktorvagt_maaling_destination.py")])
        run([sys.executable, str(ROOT / "tests" / "test_loader_start_kontrol.py")])
        print(result.stdout.strip())
        print("Reaktorvagttests: Wii-kobling, RGB8 og deterministisk kernearkiv OK")
        print("Reaktorvagttests: deterministiske data samt ugyldige regler, startpositioner og ekstreme vaerdier afvist")
        print("Reaktorvagttests: 16 lydstemmer med ikke-nulprøver OK")
        print("Reaktorvagttests: 6 destinationstilfælde OK")
        print("Reaktorvagttests: 10 RVM1-validatortilfælde OK")
        print("Reaktorvagttests: C-eksport og Python-validator er enige OK")
        print("Reaktorvagttests: 8 målingsdestinationstilfælde OK")
        print("Loaderstartkontrol: 5 skrivebeskyttede tilfælde OK")


if __name__ == "__main__":
    main()
