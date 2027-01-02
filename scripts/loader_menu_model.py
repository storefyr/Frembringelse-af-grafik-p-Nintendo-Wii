#!/usr/bin/env python3

MODE_NONE = 0x00
MODE_WIIGAMES = 0x01
MODE_NANDCHANNELS = 0x02
MODE_EMUCHANNELS = 0x04
MODE_GCGAMES = 0x08
MODE_ALL = 0xFF

LIST_MODE = 0
GRID_MODE = 1
CAROUSEL_MODE = 2
BANNERGRID_MODE = 3

DISPLAY_MODES = (LIST_MODE, GRID_MODE, CAROUSEL_MODE, BANNERGRID_MODE)
SOURCE_COMMIT = "e25c4e5b4aecaedafb9597b74f86f3ef1a06b8fb"
SOURCE_SHA256 = {
    "source/settings/SettingsEnums.h": "d28d71e62cacea7f622eb1f808684b86b1bb63d8d46556c09e5734c36ce3daf6",
    "source/menu/GameBrowseMenu.cpp": "396103d93e80e6d2bba33b49e1eef7517e8e7cb1e69abcb66849fcea5eb7b691",
    "source/usbloader/GameList.h": "d9573678cc356270a58d80991abdb94d0daf76f230c498fa30b1ba4498336742",
}


class LoaderMenuFejl(Exception):
    pass


def validate_mode(mode):
    if not isinstance(mode, int) or isinstance(mode, bool) or not 0 <= mode <= MODE_ALL:
        raise LoaderMenuFejl(f"Ugyldig LoaderMode: {mode!r}")


def validate_display(display):
    if display not in DISPLAY_MODES:
        raise LoaderMenuFejl(f"Ugyldig gameDisplay: {display!r}")


def change_display(loader_mode, current_display, requested_display, system_resources_loaded=True):
    validate_mode(loader_mode)
    validate_display(current_display)
    validate_display(requested_display)
    display = current_display
    events = []
    if requested_display == BANNERGRID_MODE and not system_resources_loaded:
        events.append("BANNERGRID_AHBPROT_FEJL")
    elif requested_display != current_display:
        display = requested_display
        events.append("ReloadBrowser")
    return {"loader_mode": loader_mode, "display": display, "events": events}


def select_title_sources(current_mode, choice, full_game_count, wbfs_init_result, show_free_space=False):
    validate_mode(current_mode)
    if choice is not None:
        validate_mode(choice)
    if not isinstance(full_game_count, int) or isinstance(full_game_count, bool) or full_game_count < 0:
        raise LoaderMenuFejl(f"Ugyldigt fuldt spilantal: {full_game_count!r}")
    if not isinstance(wbfs_init_result, int) or isinstance(wbfs_init_result, bool):
        raise LoaderMenuFejl(f"Ugyldig WBFS-retur: {wbfs_init_result!r}")
    mode = current_mode
    events = []
    if choice is None or choice == current_mode:
        return {"loader_mode": mode, "events": events}
    mode = choice
    events.append("SetLoaderMode")
    if mode & MODE_WIIGAMES and full_game_count == 0:
        events.append("WBFS_Init")
        if wbfs_init_result < 0:
            events.extend(("USB Device not initialized.", "Switching to channel list mode."))
            mode &= ~MODE_WIIGAMES
            mode |= MODE_NANDCHANNELS
        else:
            events.append("WBFS_ReInit")
        events.append("ReadGameList")
        if show_free_space:
            events.append("HDDSizeCallback")
    events.extend(("LoadTitlesFromGameTDB", "FilterList", "ReloadBrowser"))
    return {"loader_mode": mode, "events": events}


def title_source_names(mode):
    validate_mode(mode)
    names = []
    for bit, name in (
        (MODE_WIIGAMES, "Wii Games"),
        (MODE_NANDCHANNELS, "Nand Channels"),
        (MODE_EMUCHANNELS, "EmuNand Channels"),
        (MODE_GCGAMES, "GC Games"),
    ):
        if mode & bit:
            names.append(name)
    return tuple(names)
