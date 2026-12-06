"""PyInstaller entry point for the standalone Dark UI Preview executable."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from installer.gui import main  # noqa: E402


if __name__ == "__main__":
    if os.environ.get("TOTK_DARK_UI_SMOKE") == "1":
        raise SystemExit(main(["--selftest", "--preview"]))
    bundle_root = Path(getattr(sys, "_MEIPASS", ROOT))
    raise SystemExit(main(["--preview", "--root", str(bundle_root)]))
