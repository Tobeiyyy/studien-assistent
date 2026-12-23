"""Per-user folders of the assistant on this PC, outside the study folder (which may be synced or shared)."""
import os
import sys
from pathlib import Path

if sys.platform == "darwin":
    APP = LOCAL = Path.home() / "Library" / "Application Support" / "StudyAssistant"
else:
    APP = Path(os.environ.get("APPDATA", str(Path.home()))) / "StudyAssistant"         # Moodle login
    LOCAL = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "StudyAssistant"  # logs, caches
