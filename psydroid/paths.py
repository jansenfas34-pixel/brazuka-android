import os
import sys
import tempfile
from pathlib import Path

LOCAL = Path(os.environ["LOCALAPPDATA"])
DEFAULT_HOME = LOCAL / "PsyDroid"
# New installations keep the Android SDK, images and instances on drive D.
PREFERRED_HOME = Path("D:/PsyDroid")
# The folder PsyDroid keeps its files in can be moved to another drive. Where it went is written here,
# and this one file always stays in the default folder
LOCATION = DEFAULT_HOME / "location.txt"
CLEANUP = DEFAULT_HOME / "cleanup.txt"


def chosen_home():
    # Separate development/test data from the user's actual devices.
    override = os.environ.get("PSYDROID_HOME")
    if override:
        return Path(override)
    try:
        text = LOCATION.read_text(encoding="utf-8").strip()
    except OSError:
        text = ""
    if text:
        return Path(text)
    # A legacy folder may contain a failed or incomplete download. Keep it intact,
    # but use drive D by default unless the user explicitly chose another folder.
    return PREFERRED_HOME


HOME = chosen_home()
SDK = HOME / "sdk"
DATA = HOME / "data"
DOWNLOADS = HOME / "downloads"

AVD_HOME = DATA / "avd"
LOGS = DATA / "logs"
INSTANCES = DATA / "instances.json"
SETTINGS = DATA / "settings.json"
PRESETS = DATA / "presets.json"
CRASH_LOG = DATA / "crash.log"

EMULATOR = SDK / "emulator" / "emulator.exe"
ADB = SDK / "platform-tools" / "adb.exe"
DISCOVERY = {LOCAL / "Temp" / "avd" / "running", Path(tempfile.gettempdir()) / "avd" / "running"}
CONSOLE_TOKEN = Path.home() / ".emulator_console_auth_token"

BUNDLE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
ICON = BUNDLE / "assets" / "psydroid.ico"


def frame_file(instance_id):
    # The emulator only allows mapped frame files in its own temporary directories.
    # This is transient display data; Android images and user data remain in HOME.
    return Path(tempfile.gettempdir()) / f"psydroid-{instance_id}.frame"


def moved():
    return HOME != DEFAULT_HOME


def home_missing():
    if HOME == PREFERRED_HOME and not LOCATION.exists() and not os.environ.get("PSYDROID_HOME"):
        # A new data directory need not exist yet, but the drive must be present.
        return not HOME.parent.is_dir()
    return moved() and not HOME.is_dir()
