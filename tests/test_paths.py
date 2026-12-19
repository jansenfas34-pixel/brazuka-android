import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from psydroid import paths


class AndroidLocationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.old_home = root / "local" / "PsyDroid"
        self.new_home = root / "drive_d" / "PsyDroid"
        self.new_home.parent.mkdir()
        self.location = self.old_home / "location.txt"
        for name, value in (("DEFAULT_HOME", self.old_home), ("PREFERRED_HOME", self.new_home),
                            ("LOCATION", self.location)):
            patcher = patch.object(paths, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        env = patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("PSYDROID_HOME", None)

    def test_frame_file_uses_emulator_allowed_temporary_directory(self):
        with patch.object(paths.tempfile, "gettempdir", return_value=str(self.new_home.parent)):
            frame = paths.frame_file("box123")
        self.assertEqual(frame, self.new_home.parent / "psydroid-box123.frame")
        self.assertNotEqual(frame.parent, paths.DATA)

    def test_existing_old_folder_does_not_redirect_new_install_to_c(self):
        self.old_home.mkdir(parents=True)
        (self.old_home / "partial-download").write_text("preserve")
        self.assertEqual(paths.chosen_home(), self.new_home)
        self.assertTrue((self.old_home / "partial-download").is_file())

    def test_explicit_location_remains_authoritative(self):
        self.old_home.mkdir(parents=True)
        chosen = self.new_home.parent / "custom"
        self.location.write_text(str(chosen), encoding="utf-8")
        self.assertEqual(paths.chosen_home(), chosen)

    def test_testing_override_is_respected(self):
        os.environ["PSYDROID_HOME"] = str(self.old_home / "test")
        self.assertEqual(paths.chosen_home(), self.old_home / "test")

    def test_missing_drive_is_not_silently_replaced(self):
        self.new_home.parent.rmdir()
        with patch.object(paths, "HOME", self.new_home):
            self.assertTrue(paths.home_missing())

    def test_new_folder_on_existing_drive_is_not_missing(self):
        with patch.object(paths, "HOME", self.new_home):
            self.assertFalse(paths.home_missing())


if __name__ == "__main__":
    unittest.main()
