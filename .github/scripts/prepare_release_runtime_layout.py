"""Prepare the game-independent layout input used only to compile the shared release runtime libraries.

The actual per-install layout is always generated from the player's own ExeFS by the installer.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    layout_source = (ROOT / "recomp" / "layout.py").read_text(encoding="utf-8")
    match = re.search(r"^FIRST_BASE\\s*=\\s*(0x[0-9a-fA-F]+)", layout_source, re.MULTILINE)
    if not match:
        raise SystemExit("Could not find FIRST_BASE in recomp/layout.py")
    main_base = int(match.group(1), 16)

    # The release library excludes INSTALL_SIDE and is shared by 1.2.1 and 1.4.3.
    # Fail closed if a future runtime starts baking any other per-layout field into that library.
    sys.path.insert(0, str(ROOT / "tools"))
    import build_game  # noqa: E402

    library_sources = build_game.library_sources(build_game.runtime_sources())
    layout_macros: set[str] = set()
    for source in library_sources:
        if source.suffix not in (".c", ".cpp"):
            continue
        text = source.read_text(encoding="utf-8", errors="replace")
        text = re.sub(r"/\\*.*?\\*/|//[^\\r\\n]*", "", text, flags=re.DOTALL)
        layout_macros.update(
            re.findall(r"\\bMOD_[A-Z0-9_]+_(?:BASE|SIZE)\\b|\\bMOD_(?:COUNT|LIST)\\b", text)
        )

    if layout_macros != {"MOD_MAIN_BASE"}:
        raise SystemExit(
            "The shared release runtime no longer has the expected layout ABI: "
            f"found {sorted(layout_macros)}; review the release layout seed before building."
        )

    expected_path = ROOT / "tools" / "data" / "expected-v1.2.1.json"
    expected = json.loads(expected_path.read_text(encoding="utf-8"))
    if "main" not in expected.get("exefs_sha256", {}):
        raise SystemExit(f"{expected_path} has no known main ExeFS hash")

    # build_game.py --make-runtime-lib still expects layout.json, but it does not compile any lifted chunks.
    # Only MOD_MAIN_BASE is consumed by the shared runtime sources; MOD_MAIN_BASE is FIRST_BASE for every
    # supported game version. The placeholder size is never compiled into libtotkrt.a.
    generated = ROOT / "generated" / "v121"
    generated.mkdir(parents=True, exist_ok=True)
    layout = [{"name": "main", "base": f"{main_base:#x}", "size": "0x1"}]
    (generated / "layout.json").write_text(json.dumps(layout, indent=1) + "\\n", encoding="utf-8")

    header = [
        "// Release-only ABI seed; not a game layout and never shipped in the installer.",
        "#pragma once",
        "",
        f"#define MOD_MAIN_BASE {main_base:#x}ull",
        "#define MOD_MAIN_SIZE 0x1ull",
        "#define MOD_COUNT 1",
        "#define MOD_LIST(X) X(main, MAIN)",
        "",
    ]
    (generated / "layout.h").write_text("\\n".join(header), encoding="utf-8")

    print(f"Prepared release-only runtime ABI seed: MOD_MAIN_BASE={main_base:#x}")
    print("No game files or lifted code were used; the installer will generate each real layout from the player's ExeFS.")


if __name__ == "__main__":
    main()
