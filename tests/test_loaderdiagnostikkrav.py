import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCUMENT = ROOT / "LOADERDIAGNOSTIKKRAV.md"
OBSERVATION = ROOT / "LOADEROBSERVATION.md"


class LoaderDiagnostikKravTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = DOCUMENT.read_text(encoding="utf-8")
        cls.lines = cls.text.splitlines()
        cls.rows = [line for line in cls.lines if line.startswith("| OD-")]

    def test_kravids_er_entydige_og_komplette(self):
        identifiers = [row.split("|")[1].strip() for row in self.rows]
        expected = [f"OD-{number:02d}" for number in range(1, 19)]
        self.assertEqual(identifiers, expected)
        self.assertEqual(len(identifiers), len(set(identifiers)))

    def test_kravraekker_har_bevis_og_blokering(self):
        self.assertEqual(len(self.rows), 18)
        for row in self.rows:
            cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
            self.assertEqual(len(cells), 4, row)
            self.assertTrue(all(cells), row)
            self.assertIn("blokering", cells[3].lower(), row)
            self.assertNotIn("udfyldes", cells[2].lower(), row)

    def test_obligatoriske_afsnit_findes(self):
        self.assertIn("Dokumentversion: 1.0", self.text)
        for heading in (
            "## 1. Formål og spørgsmål",
            "## 2. Eksisterende udgangspunkt og genbrug",
            "## 3. Designporte",
            "## 4. Bindende kravmatrix",
            "## 5. Forbudte kald og skjulte sideeffekter",
            "## 6. Timeout og fejltilstande",
            "## 7. Krævet måleformat",
            "## 8. Offline verifikation",
            "## 9. Krævet offline bevispakke",
            "## 10. Uden for omfang",
            "## 11. Ændringskontrol",
        ):
            self.assertIn(heading, self.text)

    def test_forbudte_kald_er_registreret(self):
        for identifier in (
            "IOS_ReloadIOS",
            "IosLoader::LoadAppCios",
            "ES_AddTicket",
            "ES_DeleteTicket",
            "ISFS_Write",
            "WBFS_OpenPart",
            "MountGamePartition",
            "DeviceHandler::MountAllUSB",
            "IOS_Write",
            "CONF_SaveChanges",
            "WPAD_Shutdown",
            "SYS_ResetSystem",
            "STM_ShutdownToIdle",
        ):
            self.assertIn(identifier, self.text)
        self.assertIn("Der må ikke monteres FAT, NTFS, ext, WBFS, LUN", self.text)
        self.assertIn("Filåbning med skrive- eller tilføjelsestilstande", self.text)

    def test_timeout_og_afslutning_er_afgraenset(self):
        self.assertIn("Deadline er ikke annullering.", self.text)
        self.assertIn("`PENDING=1`", self.text)
        self.assertIn("Der må ikke startes nye kald efter timeout.", self.text)
        self.assertIn("uendelig løkke", self.text)
        self.assertIn("manuel strømafbrydelse", self.text)
        self.assertIn("uden afventende kald", self.text)
        self.assertIn("den fysiske port blokeret", self.text)

    def test_ios249kontrol_genbrug_er_betinget(self):
        self.assertIn("ios249kontrol/source/main.c:124-187", self.text)
        self.assertIn("ios249kontrol/source/main.c:400", self.text)
        self.assertIn("ios249kontrol/source/main.c:381", self.text)
        self.assertIn("ios249kontrol/source/main.c:405", self.text)
        self.assertIn("ios249kontrol/source/main.c:422", self.text)
        self.assertIn("Programmet må ikke genbruges uændret eller køres fysisk.", self.text)
        self.assertIn("Disse fejlveje må ikke kopieres.", self.text)

    def test_maaleformat_og_fortolkning_er_komplet(self):
        for field in (
            "ENTRY_IOS",
            "ENTRY_REV",
            "EXIT_IOS",
            "EXIT_REV",
            "CALL",
            "PATH",
            "CLASS",
            "OPEN_RC",
            "IOCTL_RC",
            "CLOSE_RC",
            "COUNT",
            "DEVICE_ID",
            "ELAPSED_MS",
            "PENDING",
        ):
            self.assertIn(f"`{field}`", self.text)
        self.assertIn("En negativ åbningsretur betyder, at åbningen fejlede.", self.text)
        self.assertIn("En lukkefejl skal beholdes som en selvstændig fejl", self.text)
        self.assertIn("En samlet visning som `USB OK` er forbudt", self.text)

    def test_fysisk_port_og_scope_er_lukket(self):
        self.assertIn("Der bestilles ingen installation, fysisk start eller Wii-måling.", self.text)
        self.assertIn("separat udtrykkelig godkendelse", self.text)
        self.assertIn("| Fysisk godkendelse | Ikke registreret. |", self.text)
        self.assertIn("Stopporten er lukket", self.text)
        self.assertIn("nye generelle stopportmålinger", self.text)
        self.assertIn("push til `wiidev/usbloadergx`", self.text)
        self.assertIn("Den fysiske port forbliver lukket", self.text)

    def test_bevisgraenser_og_offline_verifikation(self):
        self.assertIn(
            "Den beviser ikke sektorlæsning, FAT-montering, WBFS-adgang, filadgang eller USB Loader GX-funktion.",
            self.text,
        )
        self.assertIn("Kompilering, tests og CI er ikke fysisk validering.", self.text)
        self.assertIn("To uafhængige bygninger", self.text)
        self.assertIn("byteidentiske artefakter", self.text)
        self.assertIn("### Nuværende åbne blokke", self.text)
        self.assertIn("| Kommandoeftersyn for det nye design | Ikke udført. |", self.text)
        self.assertIn("| Sikker afslutning efter timeout | Ikke bevist. |", self.text)

    def test_links_sprog_og_ingen_pladsholdere(self):
        observation = OBSERVATION.read_text(encoding="utf-8")
        self.assertIn("[LOADEROBSERVATION.md](LOADEROBSERVATION.md)", self.text)
        self.assertIn("LOADERDIAGNOSTIKKRAV.md", observation)
        self.assertNotIn("/main/", self.text)
        for url in re.findall(r"https://raw\.githubusercontent\.com/\S+", self.text):
            self.assertRegex(url, r"/[0-9a-f]{40}(?:/|$)")
        for placeholder in ("TBD", "TODO", "udfyldes", "???"):
            self.assertNotIn(placeholder, self.text)
        for word in ("jeg", "du", "dig", "mig", "software", "hardware", "OS", "prompt"):
            self.assertIsNone(re.search(rf"\b{re.escape(word)}\b", self.text), word)


if __name__ == "__main__":
    unittest.main(verbosity=1)
