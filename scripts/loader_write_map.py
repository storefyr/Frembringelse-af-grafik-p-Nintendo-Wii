#!/usr/bin/env python3
import loaderobservation as observation

SETTINGS_LOAD_CALL = 0x80B99620
SETTINGS_LOAD_RELOAD_CALL = 0x80C62BB0
SETTINGS_LOAD = 0x80BEEF0C
FIND_CONFIG_CALL = 0x80BEEF24
FIND_CONFIG = 0x80BEB828
FIND_CONFIG_END = 0x80BEBAC8
SET_DEFAULT_CALL = 0x80BEEF2C
SET_DEFAULT = 0x80BEC254
RESET = 0x80BECA9C
RESET_SET_DEFAULT_CALL = 0x80BECAB0
RESET_FIND_CONFIG_CALL = 0x80BECAB8
SETTINGS_SAVE = 0x80BEBAC8
SAVE_FIND_CONFIG_CALL = 0x80BEBADC
SAVE_IMPLEMENTATION = 0x80BEA3AC
SAVE_CREATE_SUBFOLDER_CALL = 0x80BEA3EC
SAVE_FOPEN_CALL = 0x80BEA428
APP_CLEANUP_SAVE_CALL = 0x80B90E10
CHECK_FILE = 0x80C6BC08
FOPEN = 0x80D81DBC
CREATE_SUBFOLDER = 0x80C6BF3C
WRITE_MODE_ADDRESS = 0x80DC0D18
WRITE_MODE = b"wb"
SAVE_WRITE_MODE_ADDRESS = 0x80F379D4
SAVE_WRITE_MODE = b"w"

MAIN_MENU = 0x80B98794
MAIN_MENU_CALL = 0x80B98C38
MAIN_MENU_MOUNT_CALL = 0x80B98A5C
MAIN_MENU_GLOBAL_SETTINGS_CALL = 0x80B98B18
MAIN_MENU_GAME_BROWSE_CALL = 0x80B98A98
QUICK_GAME_BOOT = 0x80B99ECC
QUICK_GAME_BOOT_CALL = 0x80B9A3B4
QUICK_GAME_BOOT_MOUNT_CALL = 0x80B99EEC
MOUNT_GAME_PARTITION = 0x80BD0280
GAME_BOOTER_MOUNT_CALL = 0x80BCE89C
ORIGINAL_MOUNT_GAME_PARTITION_CALLS = (
    MAIN_MENU_MOUNT_CALL,
    QUICK_GAME_BOOT_MOUNT_CALL,
    GAME_BOOTER_MOUNT_CALL,
)
DIAGNOSTIC_MOUNT_GAME_PARTITION_CALLS = (
    MAIN_MENU_MOUNT_CALL,
    GAME_BOOTER_MOUNT_CALL,
)
IOS_GET_VERSION = 0x80D607B0
LOAD_GAME_CIOS = 0x80BC8DFC
GAME_BOOTER_IOS_GET_VERSION_CALL = 0x80BCE870
GAME_BOOTER_LOAD_GAME_CIOS_CALL = 0x80BCE894
GAME_BOOTER_SHOW_GUI_INSTRUCTION = 0x80BCE898
WBFS_OPEN_PART = 0x80BD1EF8
PARTITION_CHOICE_WBFS_OPEN_PART_CALL = 0x80BD0744
PARTITION_CHOICE_ASSIGNMENT_INSTRUCTION = 0x80BD074C
MENU_LANGUAGE_SELECT = 0x80BF8C94
MENU_LANGUAGE_SELECT_CALL = 0x80C049E0
LOAD_LANGUAGE = 0x80BEBB14
LANGUAGE_DEFAULT_LOAD_CALL = 0x80BF9730
LANGUAGE_FALLBACK_LOAD_CALL = 0x80BF9940
LANGUAGE_SELECTED_LOAD_CALL = 0x80BF9960
GLOBAL_SETTINGS_EXECUTE = 0x80C07E94
FLYING_BUTTONS_CONSTRUCTOR = 0x80C02648
GLOBAL_SETTINGS_CONSTRUCTOR_CALL = 0x80C07ECC
FLYING_BUTTONS_MAIN_LOOP = 0x80C02258
FLYING_BUTTONS_SLEEP_CALL = 0x80C02274
FLYING_BUTTONS_DIRECT_CALLS = (0x80C59150, 0x80C5CD60)
GLOBAL_SETTINGS_VTABLE = 0x80DCA9E8
GAME_BROWSE_EXECUTE = 0x80C6606C
GAME_BROWSE_MAIN_LOOP = 0x80C621A4
GAME_BROWSE_MAIN_LOOP_CALLS = (0x80C660F8, 0x80C66160)
HALT_GUI = 0x80B986C8
BANNER_ASYNC_HALT_THREAD = 0x80C3EE7C
BGMUSIC_PAUSE = 0x80C72988
GAME_BROWSE_HALT_GUI_CALL = 0x80C62B54
GAME_BROWSE_HALT_THREAD_CALL = 0x80C62B5C
GAME_BROWSE_PAUSE_CALL = 0x80C62B68
GAME_BROWSE_LOAD_LANGUAGE_CALL = 0x80C62BE4
APP_CLEANUP = 0x80B90DC0
BANNER_ASYNC_THREAD_EXIT = 0x80C3EED8
APP_CLEANUP_THREAD_EXIT_CALL = 0x80B90DFC
EXIT_GUI_THREADS = 0x80B98728
APP_CLEANUP_EXIT_GUI_THREADS_CALL = 0x80B90E14
SYS_BACK_TO_LOADER = 0x80B914D8
SYS_BACK_TO_LOADER_CLEANUP_CALL = 0x80B914F4
WBFS_CLOSE_ALL = 0x80BD169C
SYS_BACK_TO_LOADER_WBFS_CLOSE_CALL = 0x80B914F8
DEVICE_HANDLER_DESTROY = 0x80BC5364
SYS_BACK_TO_LOADER_DEVICE_HANDLER_CALL = 0x80B914FC
USB_DEINITIALIZE = 0x80D63F68
SYS_BACK_TO_LOADER_USB_DEINITIALIZE_CALL = 0x80B91500
USLEEP = 0x80D7FD00
GAME_BOOTER_BOOT_GAME = 0x80BCE594
GAME_BOOTER_BOOT_GAME_CALL = 0x80C212E4
QUICK_GAME_BOOT_BOOT_GAME_TAIL = 0x80B99FA0
APP_CLEANUP_WRAPPER_TAIL = 0x80B91198
SYS_BACK_TO_LOADER_CALLS = (
    0x80B999F8,
    0x80B99D8C,
    0x80BCD220,
    0x80BCEEC4,
    0x80BCF04C,
    0x80C0BC64,
    0x80C5A18C,
)
DIAGNOSTIC_SYS_BACK_TO_LOADER_CALLS = tuple(
    sorted(SYS_BACK_TO_LOADER_CALLS + (observation.CLEANUP,))
)
PLAYLOG_DELETE = 0x80C8D254
PLAYLOG_DELETE_CALLS = (
    0x80B911EC,
    0x80B91258,
    0x80B912F0,
    0x80B91370,
    0x80B913F8,
    0x80B914D0,
    0x80B9154C,
    0x80B9161C,
)
DIAGNOSTIC_PLAYLOG_DELETE_CALLS = tuple(
    address for address in PLAYLOG_DELETE_CALLS if address != 0x80B9154C
)
GAME_LIST_LOAD_UNFILTERED = 0x80BD4D1C
MOUNT_GAME_PARTITION_LOAD_UNFILTERED_CALL = 0x80BD0458
NEW_TITLES_CONSTRUCTOR = 0x80BF8700
NEW_TITLES_CONSTRUCTOR_CALLS = (
    0x80B9B87C,
    0x80BB2408,
    0x80BD3A1C,
    0x80BD3C0C,
    0x80BD3D24,
    0x80BD4A50,
    0x80BD4F18,
)
NEW_TITLES_CONSTRUCTOR_RELOAD_TAIL = 0x80BF8710
NEW_TITLES_DESTRUCTOR = 0x80BF82FC
NEW_TITLES_RELOAD = 0x80BF840C
NEW_TITLES_CHECK_GAME = 0x80BF8714
NEW_TITLES_CHECK_GAME_CALLS = (0x80BD376C, 0x80BD3CB0, 0x80BD3D34)
NEW_TITLES_SAVE = 0x80BF8934
APP_CLEANUP_NEW_TITLES_CALL = 0x80B90F64
NEW_TITLES_SAVE_CALLS = (0x80BD4910, 0x80BD4A5C, 0x80BD4DD0)
LOAD_UNFILTERED_NEW_TITLES_SAVE_CALL = 0x80BD4DD0
NEW_TITLES_DESTRUCTOR_FOPEN_CALL = 0x80BF8394
NEW_TITLES_RELOAD_READ_CALL = 0x80BF84C0
NEW_TITLES_RELOAD_WRITE_CALL = 0x80BF8664
NEW_TITLES_SAVE_FOPEN_CALL = 0x80BF898C
NEW_TITLES_FILENAME_ADDRESS = 0x80DC8AFC
NEW_TITLES_FILENAME = b"GameTimestamps.txt"
NEW_TITLES_LINE_FORMAT_ADDRESS = 0x80DC8B10
NEW_TITLES_LINE_FORMAT = b"%.6s:%lld\n"
NEW_TITLES_PATH_FORMAT_ADDRESS = 0x80DC0D10
NEW_TITLES_PATH_FORMAT = b"%s/%s"
READ_MODE_ADDRESS = 0x80DC3814
READ_MODE = b"rb"
GAME_STATISTICS_SAVE = 0x80BFB428
GAME_STATISTICS_SAVE_CALLS = (
    0x80B99F78,
    0x80BFD808,
    0x80C0E3F4,
    0x80C11610,
    0x80C11960,
    0x80C1C9B0,
    0x80C212DC,
    0x80C21590,
    0x80C219A4,
)
QUICK_GAME_BOOT_GET_PLAY_COUNT_CALL = 0x80B99F60
QUICK_GAME_BOOT_SET_PLAY_COUNT_CALL = 0x80B99F70
QUICK_GAME_BOOT_SAVE_CALL = 0x80B99F78
GAME_STATISTICS_GET_PLAY_COUNT = 0x80BFB630
GAME_STATISTICS_SET_PLAY_COUNT = 0x80BFC054
GAME_STATISTICS_CREATE_SUBFOLDER_CALL = 0x80BFB46C
GAME_STATISTICS_FOPEN_CALL = 0x80BFB4A8

SAVE_SITE_IDENTITIES = (
    (0x80BD0750, "PartitionChoice() indlejret i MountGamePartition() efter partitionsvalg"),
    (0x80BF9738, "MenuLanguageSelect() efter valg af standardsprog"),
    (0x80BF9948, "MenuLanguageSelect() efter filfejl eller valgt sprogfil"),
    (0x80C025E4, "FlyingButtonsMenu::MainLoop() ved HOME-knappen"),
    (0x80C076B8, "GlobalSettings::~GlobalSettings() destruktorvariant"),
    (0x80C07E28, "GlobalSettings::~GlobalSettings() slettedestruktorvariant"),
    (0x80C07F68, "Indlejret sletning i GlobalSettings::Execute()"),
    (0x80C62B70, "GameBrowseMenu::MainLoop() ved SD-genmontering"),
)

FIND_CONFIG_CALLS = (
    SAVE_FIND_CONFIG_CALL,
    RESET_FIND_CONFIG_CALL,
    FIND_CONFIG_CALL,
)
SETTINGS_LOAD_CALLS = (
    SETTINGS_LOAD_CALL,
    SETTINGS_LOAD_RELOAD_CALL,
)
SETTINGS_SAVE_CALLS = (
    APP_CLEANUP_SAVE_CALL,
    0x80BD0750,
    0x80BF9738,
    0x80BF9948,
    0x80C025E4,
    0x80C076B8,
    0x80C07E28,
    0x80C07F68,
    0x80C62B70,
)
DIAGNOSTIC_SETTINGS_SAVE_CALLS = tuple(
    address for address in SETTINGS_SAVE_CALLS if address != APP_CLEANUP_SAVE_CALL
)
XREF_SPECS = (
    (FIND_CONFIG, FIND_CONFIG_CALLS, FIND_CONFIG_CALLS),
    (SETTINGS_LOAD, SETTINGS_LOAD_CALLS, SETTINGS_LOAD_CALLS),
    (SETTINGS_SAVE, SETTINGS_SAVE_CALLS, DIAGNOSTIC_SETTINGS_SAVE_CALLS),
    (
        MOUNT_GAME_PARTITION,
        ORIGINAL_MOUNT_GAME_PARTITION_CALLS,
        DIAGNOSTIC_MOUNT_GAME_PARTITION_CALLS,
    ),
    (QUICK_GAME_BOOT, (QUICK_GAME_BOOT_CALL,), ()),
    (MAIN_MENU, (MAIN_MENU_CALL,), (MAIN_MENU_CALL,)),
    (
        GLOBAL_SETTINGS_EXECUTE,
        (MAIN_MENU_GLOBAL_SETTINGS_CALL,),
        (MAIN_MENU_GLOBAL_SETTINGS_CALL,),
    ),
    (
        GAME_BROWSE_EXECUTE,
        (MAIN_MENU_GAME_BROWSE_CALL,),
        (MAIN_MENU_GAME_BROWSE_CALL,),
    ),
    (GAME_BROWSE_MAIN_LOOP, GAME_BROWSE_MAIN_LOOP_CALLS, GAME_BROWSE_MAIN_LOOP_CALLS),
    (MENU_LANGUAGE_SELECT, (MENU_LANGUAGE_SELECT_CALL,), (MENU_LANGUAGE_SELECT_CALL,)),
    (FLYING_BUTTONS_MAIN_LOOP, FLYING_BUTTONS_DIRECT_CALLS, FLYING_BUTTONS_DIRECT_CALLS),
    (
        SYS_BACK_TO_LOADER,
        SYS_BACK_TO_LOADER_CALLS,
        DIAGNOSTIC_SYS_BACK_TO_LOADER_CALLS,
    ),
    (PLAYLOG_DELETE, PLAYLOG_DELETE_CALLS, DIAGNOSTIC_PLAYLOG_DELETE_CALLS),
    (GAME_BOOTER_BOOT_GAME, (GAME_BOOTER_BOOT_GAME_CALL,), (GAME_BOOTER_BOOT_GAME_CALL,)),
    (GAME_STATISTICS_SAVE, GAME_STATISTICS_SAVE_CALLS, GAME_STATISTICS_SAVE_CALLS),
    (
        NEW_TITLES_CONSTRUCTOR,
        NEW_TITLES_CONSTRUCTOR_CALLS,
        NEW_TITLES_CONSTRUCTOR_CALLS,
    ),
    (
        NEW_TITLES_DESTRUCTOR,
        (APP_CLEANUP_NEW_TITLES_CALL,),
        (APP_CLEANUP_NEW_TITLES_CALL,),
    ),
    (NEW_TITLES_CHECK_GAME, NEW_TITLES_CHECK_GAME_CALLS, NEW_TITLES_CHECK_GAME_CALLS),
    (NEW_TITLES_SAVE, NEW_TITLES_SAVE_CALLS, NEW_TITLES_SAVE_CALLS),
)
MODE_SPECS = (
    (WRITE_MODE_ADDRESS, WRITE_MODE),
    (SAVE_WRITE_MODE_ADDRESS, SAVE_WRITE_MODE),
)
WORD_SPECS = (
    (GLOBAL_SETTINGS_VTABLE, 0x80C0768C),
    (GLOBAL_SETTINGS_VTABLE + 4, 0x80C07DFC),
    (GLOBAL_SETTINGS_VTABLE + 0x34, FLYING_BUTTONS_MAIN_LOOP),
    (GLOBAL_SETTINGS_VTABLE + 0x3C, 0x80C039C0),
)
INSTRUCTION_SPECS = (
    (GAME_BOOTER_SHOW_GUI_INSTRUCTION, 0x38600000),
    (PARTITION_CHOICE_ASSIGNMENT_INSTRUCTION, 0xB3DF1688),
    (FLYING_BUTTONS_MAIN_LOOP, 0x9421FFE8),
    (FLYING_BUTTONS_MAIN_LOOP + 8, 0x7C0802A6),
)
IDENTITY_STRING_SPECS = (
    (NEW_TITLES_FILENAME_ADDRESS, NEW_TITLES_FILENAME),
    (NEW_TITLES_LINE_FORMAT_ADDRESS, NEW_TITLES_LINE_FORMAT),
    (NEW_TITLES_PATH_FORMAT_ADDRESS, NEW_TITLES_PATH_FORMAT),
    (READ_MODE_ADDRESS, READ_MODE),
)
TAIL_CALL_SPECS = (
    ("AppCleanUp()-wrapperens halékald", APP_CLEANUP_WRAPPER_TAIL, APP_CLEANUP),
    (
        "QuickGameBoot() -> GameBooter::BootGame()",
        QUICK_GAME_BOOT_BOOT_GAME_TAIL,
        GAME_BOOTER_BOOT_GAME,
    ),
    (
        "NewTitles()-konstruktør -> NewTitles::Reload()",
        NEW_TITLES_CONSTRUCTOR_RELOAD_TAIL,
        NEW_TITLES_RELOAD,
    ),
)
CALL_SPECS = (
    ("Settings.Load() ved start", SETTINGS_LOAD_CALL, SETTINGS_LOAD),
    ("andet direkte kald til Settings.Load()", SETTINGS_LOAD_RELOAD_CALL, SETTINGS_LOAD),
    ("Settings.Load() -> FindConfig()", FIND_CONFIG_CALL, FIND_CONFIG),
    ("Settings.Load() -> SetDefault()", SET_DEFAULT_CALL, SET_DEFAULT),
    ("Reset() -> SetDefault()", RESET_SET_DEFAULT_CALL, SET_DEFAULT),
    ("Reset() -> FindConfig()", RESET_FIND_CONFIG_CALL, FIND_CONFIG),
    ("Settings.Save() -> FindConfig()", SAVE_FIND_CONFIG_CALL, FIND_CONFIG),
    ("CheckFile apps", 0x80BEB8F0, CHECK_FILE),
    ("CheckFile config", 0x80BEB980, CHECK_FILE),
    ("fopen wb apps", 0x80BEBA10, FOPEN),
    ("CreateSubfolder config", 0x80BEBA50, CREATE_SUBFOLDER),
    ("fopen wb config", 0x80BEBA74, FOPEN),
    ("Save-implementering -> CreateSubfolder()", SAVE_CREATE_SUBFOLDER_CALL, CREATE_SUBFOLDER),
    ("Save-implementering -> fopen w", SAVE_FOPEN_CALL, FOPEN),
    ("MainMenu() -> MountGamePartition()", MAIN_MENU_MOUNT_CALL, MOUNT_GAME_PARTITION),
    ("MainMenu() -> GlobalSettings::Execute()", MAIN_MENU_GLOBAL_SETTINGS_CALL, GLOBAL_SETTINGS_EXECUTE),
    ("MainMenu() -> GameBrowseMenu::Execute()", MAIN_MENU_GAME_BROWSE_CALL, GAME_BROWSE_EXECUTE),
    ("GameBooter::BootGame() -> IOS_GetVersion()", GAME_BOOTER_IOS_GET_VERSION_CALL, IOS_GET_VERSION),
    ("GameBooter::BootGame() -> LoadGameCios()", GAME_BOOTER_LOAD_GAME_CIOS_CALL, LOAD_GAME_CIOS),
    ("GameBooter::BootGame() -> MountGamePartition()", GAME_BOOTER_MOUNT_CALL, MOUNT_GAME_PARTITION),
    ("PartitionChoice() -> WBFS_OpenPart()", PARTITION_CHOICE_WBFS_OPEN_PART_CALL, WBFS_OPEN_PART),
    ("GuiSettingsMenu::GetMenuInternal() -> MenuLanguageSelect()", MENU_LANGUAGE_SELECT_CALL, MENU_LANGUAGE_SELECT),
    ("MenuLanguageSelect() -> LoadLanguage() for standard", LANGUAGE_DEFAULT_LOAD_CALL, LOAD_LANGUAGE),
    ("MenuLanguageSelect() -> LoadLanguage() for filfejl", LANGUAGE_FALLBACK_LOAD_CALL, LOAD_LANGUAGE),
    ("MenuLanguageSelect() -> LoadLanguage() for valgt fil", LANGUAGE_SELECTED_LOAD_CALL, LOAD_LANGUAGE),
    ("GlobalSettings::Execute() -> FlyingButtonsMenu()-konstruktør", GLOBAL_SETTINGS_CONSTRUCTOR_CALL, FLYING_BUTTONS_CONSTRUCTOR),
    ("FlyingButtonsMenu::MainLoop() -> usleep()", FLYING_BUTTONS_SLEEP_CALL, USLEEP),
    ("GameBrowseMenu::Execute() -> MainLoop()", GAME_BROWSE_MAIN_LOOP_CALLS[0], GAME_BROWSE_MAIN_LOOP),
    ("GameBrowseMenu::Execute() -> alternativ MainLoop()", GAME_BROWSE_MAIN_LOOP_CALLS[1], GAME_BROWSE_MAIN_LOOP),
    ("GameBrowseMenu() -> HaltGui()", GAME_BROWSE_HALT_GUI_CALL, HALT_GUI),
    ("GameBrowseMenu() -> BannerAsync::HaltThread()", GAME_BROWSE_HALT_THREAD_CALL, BANNER_ASYNC_HALT_THREAD),
    ("GameBrowseMenu() -> bgMusic->Pause()", GAME_BROWSE_PAUSE_CALL, BGMUSIC_PAUSE),
    ("GameBrowseMenu() -> LoadLanguage()", GAME_BROWSE_LOAD_LANGUAGE_CALL, LOAD_LANGUAGE),
    ("AppCleanUp() -> BannerAsync::ThreadExit()", APP_CLEANUP_THREAD_EXIT_CALL, BANNER_ASYNC_THREAD_EXIT),
    ("AppCleanUp() -> ExitGUIThreads()", APP_CLEANUP_EXIT_GUI_THREADS_CALL, EXIT_GUI_THREADS),
    ("Sys_BackToLoader() -> AppCleanUp()", SYS_BACK_TO_LOADER_CLEANUP_CALL, APP_CLEANUP),
    ("Sys_BackToLoader() -> WBFS_CloseAll()", SYS_BACK_TO_LOADER_WBFS_CLOSE_CALL, WBFS_CLOSE_ALL),
    ("Sys_BackToLoader() -> DeviceHandler::DestroyInstance()", SYS_BACK_TO_LOADER_DEVICE_HANDLER_CALL, DEVICE_HANDLER_DESTROY),
    ("Sys_BackToLoader() -> USB_Deinitialize()", SYS_BACK_TO_LOADER_USB_DEINITIALIZE_CALL, USB_DEINITIALIZE),
    (
        "MountGamePartition() -> GameList::LoadUnfiltered()",
        MOUNT_GAME_PARTITION_LOAD_UNFILTERED_CALL,
        GAME_LIST_LOAD_UNFILTERED,
    ),
    (
        "GameList::LoadUnfiltered() -> NewTitles::Save()",
        LOAD_UNFILTERED_NEW_TITLES_SAVE_CALL,
        NEW_TITLES_SAVE,
    ),
    (
        "QuickGameBoot() -> GameStatistics.GetPlayCount()",
        QUICK_GAME_BOOT_GET_PLAY_COUNT_CALL,
        GAME_STATISTICS_GET_PLAY_COUNT,
    ),
    (
        "QuickGameBoot() -> GameStatistics.SetPlayCount()",
        QUICK_GAME_BOOT_SET_PLAY_COUNT_CALL,
        GAME_STATISTICS_SET_PLAY_COUNT,
    ),
    (
        "QuickGameBoot() -> GameStatistics.Save()",
        QUICK_GAME_BOOT_SAVE_CALL,
        GAME_STATISTICS_SAVE,
    ),
    (
        "GameStatistics.Save() -> CreateSubfolder()",
        GAME_STATISTICS_CREATE_SUBFOLDER_CALL,
        CREATE_SUBFOLDER,
    ),
    ("GameStatistics.Save() -> fopen w", GAME_STATISTICS_FOPEN_CALL, FOPEN),
    (
        "AppCleanUp() -> NewTitles::~NewTitles()",
        APP_CLEANUP_NEW_TITLES_CALL,
        NEW_TITLES_DESTRUCTOR,
    ),
    (
        "NewTitles::~NewTitles() -> fopen wb",
        NEW_TITLES_DESTRUCTOR_FOPEN_CALL,
        FOPEN,
    ),
    ("NewTitles::Reload() -> fopen rb", NEW_TITLES_RELOAD_READ_CALL, FOPEN),
    ("NewTitles::Reload() -> fopen wb", NEW_TITLES_RELOAD_WRITE_CALL, FOPEN),
    ("NewTitles::Save() -> fopen wb", NEW_TITLES_SAVE_FOPEN_CALL, FOPEN),
)


class WriteMapError(Exception):
    pass


def assert_branch(data, address, target, label, link):
    instruction = observation.read_instruction(data, address)
    expected = 1 if link else 0
    if instruction >> 26 != 18 or instruction & 3 != expected:
        description = "et direkte relativt kald" if link else "et relativt halékald"
        raise WriteMapError(f"{label} ved {address:#x} er ikke {description}")
    actual = observation.branch_target(address, instruction)
    if actual != target:
        raise WriteMapError(f"{label} ved {address:#x} peger på {actual:#x}, ikke {target:#x}")


def assert_call(data, address, target, label):
    assert_branch(data, address, target, label, True)


def assert_tail_call(data, address, target, label):
    assert_branch(data, address, target, label, False)


def direct_branch_sites(data, target, link=None):
    text_offsets, _, text_addresses, _, text_sizes, _ = observation.dol_sections(data)
    calls = []
    for offset, address, size in zip(text_offsets, text_addresses, text_sizes):
        if not size:
            continue
        if offset + size > len(data):
            raise WriteMapError("DOL-tekstsektionen ligger uden for filen")
        for relative in range(0, size - 3, 4):
            instruction = int.from_bytes(data[offset + relative:offset + relative + 4], "big")
            if instruction >> 26 != 18 or instruction & 2:
                continue
            if link is not None and bool(instruction & 1) != link:
                continue
            site = address + relative
            if observation.branch_target(site, instruction) == target:
                calls.append(site)
    return tuple(sorted(calls))


def direct_calls(data, target):
    return direct_branch_sites(data, target, True)


def assert_call_sites(data, diagnostic=False):
    for target, original_expected, diagnostic_expected in XREF_SPECS:
        expected = diagnostic_expected if diagnostic else original_expected
        actual = direct_calls(data, target)
        if actual != expected:
            actual_text = ", ".join(f"{address:#x}" for address in actual)
            expected_text = ", ".join(f"{address:#x}" for address in expected)
            raise WriteMapError(
                f"Direkte kald til {target:#x} er {actual_text}; forventet {expected_text}"
            )


def data_word(data, address):
    offset = observation.string_offset(data, address, 4)
    return int.from_bytes(data[offset:offset + 4], "big")


def assert_write_map(data, diagnostic=False):
    for label, address, target in CALL_SPECS:
        assert_call(data, address, target, label)
    for label, address, target in TAIL_CALL_SPECS:
        assert_tail_call(data, address, target, label)
    for address, expected in MODE_SPECS + IDENTITY_STRING_SPECS:
        if observation.read_string(data, address, len(expected)) != expected:
            raise WriteMapError(f"Strengen ved {address:#x} er uventet")
    for address, expected in WORD_SPECS:
        if data_word(data, address) != expected:
            raise WriteMapError(f"Vtable-pegeren ved {address:#x} er uventet")
    for address, expected in INSTRUCTION_SPECS:
        if observation.read_instruction(data, address) != expected:
            raise WriteMapError(f"Identifikationsinstruktionen ved {address:#x} er uventet")
    assert_call_sites(data, diagnostic)
    return CALL_SPECS


def verify_unchanged(original, diagnostic):
    assert_write_map(original)
    assert_write_map(diagnostic, diagnostic=True)
    for label, address, _ in CALL_SPECS + TAIL_CALL_SPECS:
        if observation.read_instruction(original, address) != observation.read_instruction(diagnostic, address):
            raise WriteMapError(f"{label} er ændret ved {address:#x}")
    for address in range(FIND_CONFIG, FIND_CONFIG_END, 4):
        if observation.read_instruction(original, address) != observation.read_instruction(diagnostic, address):
            raise WriteMapError(f"FindConfig() er ændret ved {address:#x}")
    for address, expected in MODE_SPECS + IDENTITY_STRING_SPECS:
        if observation.read_string(original, address, len(expected)) != observation.read_string(
            diagnostic, address, len(expected)
        ):
            raise WriteMapError(f"Strengen er ændret ved {address:#x}")
    for address, expected in WORD_SPECS:
        if data_word(original, address) != data_word(diagnostic, address):
            raise WriteMapError(f"Vtable-pegeren er ændret ved {address:#x}")
    for address, expected in INSTRUCTION_SPECS:
        if observation.read_instruction(original, address) != observation.read_instruction(
            diagnostic, address
        ):
            raise WriteMapError(f"Identifikationsinstruktionen er ændret ved {address:#x}")
    return CALL_SPECS
