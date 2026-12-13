#!/usr/bin/env python3
"""
ReaFull Theme Customizer, Consolidator & Icon Unifier.
Consolidates ReaFull ColorThemes into 4 stylized studio themes:
  - ReaFull (Standard Studio Slate)
  - ReaFull Pro (Obsidian Dark Console)
  - ReaPT (Pro Tools Dark - Default)
  - ReaPTC (Pro Tools Classic)
Unifies toolbar PNG icons across all 4 themes and Data/toolbar_icons/.
"""

import os
import shutil
import tempfile
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
THEMES_DIR = BASE_DIR / "assets" / "ColorThemes"
DATA_TOOLBAR_DIR = BASE_DIR / "assets" / "Data" / "toolbar_icons"


def rgb_to_reaper(r: int, g: int, b: int) -> int:
    """Convert RGB (0-255) to REAPER 0x00BBGGRR COLORREF integer."""
    return r + (g << 8) + (b << 16)


THEME_SPECS = [
    {
        "src_zip": "ReaFull Gray.ReaperThemeZip",
        "out_zip": "ReaFull.ReaperThemeZip",
        "theme_name": "ReaFull",
        "colors": {
            "col_main_bg2": rgb_to_reaper(31, 36, 44),      # #1F242C
            "col_main_text2": rgb_to_reaper(228, 236, 245), # #E4ECF5
            "col_arrangebg": rgb_to_reaper(36, 41, 51),     # #242933
            "col_tl_bg": rgb_to_reaper(32, 37, 46),         # #20252E
            "col_tr1_bg": rgb_to_reaper(74, 81, 92),        # #4A515C
            "col_tr2_bg": rgb_to_reaper(67, 74, 84),        # #434A54
            "col_seltrack": rgb_to_reaper(38, 73, 97),      # #264961
            "col_seltrack2": rgb_to_reaper(45, 85, 112),    # #2D5570
            "playcursor_color": rgb_to_reaper(0, 212, 255), # #00D4FF
            "col_cursor": rgb_to_reaper(225, 245, 255),     # #E1F5FF
            "col_cursor2": rgb_to_reaper(0, 212, 255),      # #00D4FF
            "col_marker": rgb_to_reaper(0, 212, 255),       # #00D4FF
            "col_region": rgb_to_reaper(245, 166, 35),      # #F5A623
            "arrange_vgrid": rgb_to_reaper(52, 59, 71),     # #343B47
        },
    },
    {
        "src_zip": "ReaFull Pro.ReaperThemeZip",
        "out_zip": "ReaFull Pro.ReaperThemeZip",
        "theme_name": "ReaFull Pro",
        "colors": {
            "col_main_bg2": rgb_to_reaper(20, 24, 32),      # #141820
            "col_main_text2": rgb_to_reaper(220, 230, 242), # #DCE6F2
            "col_arrangebg": rgb_to_reaper(24, 29, 38),     # #181D26
            "col_tl_bg": rgb_to_reaper(20, 25, 34),         # #141922
            "col_tr1_bg": rgb_to_reaper(37, 43, 54),        # #252B36
            "col_tr2_bg": rgb_to_reaper(32, 38, 48),        # #202630
            "col_seltrack": rgb_to_reaper(27, 59, 80),      # #1B3B50
            "col_seltrack2": rgb_to_reaper(34, 72, 96),     # #224860
            "playcursor_color": rgb_to_reaper(0, 212, 255), # #00D4FF
            "col_cursor": rgb_to_reaper(225, 245, 255),     # #E1F5FF
            "col_cursor2": rgb_to_reaper(0, 212, 255),      # #00D4FF
            "col_marker": rgb_to_reaper(0, 212, 255),       # #00D4FF
            "col_region": rgb_to_reaper(245, 166, 35),      # #F5A623
            "arrange_vgrid": rgb_to_reaper(42, 49, 62),     # #2A313E
        },
    },
    {
        "src_zip": "ReaFull PT Dark.ReaperThemeZip",
        "out_zip": "ReaPT.ReaperThemeZip",
        "theme_name": "ReaPT",
        "colors": {
            "col_main_bg2": rgb_to_reaper(31, 34, 39),      # #1F2227
            "col_main_text2": rgb_to_reaper(216, 226, 236), # #D8E2EC
            "col_arrangebg": rgb_to_reaper(35, 39, 45),     # #23272D
            "col_tl_bg": rgb_to_reaper(28, 31, 36),         # #1C1F24
            "col_tr1_bg": rgb_to_reaper(58, 63, 71),        # #3A3F47
            "col_tr2_bg": rgb_to_reaper(53, 58, 66),        # #353A42
            "col_seltrack": rgb_to_reaper(27, 73, 120),     # #1B4978
            "col_seltrack2": rgb_to_reaper(33, 86, 140),    # #21568C
            "playcursor_color": rgb_to_reaper(0, 212, 255), # #00D4FF
            "col_cursor": rgb_to_reaper(225, 245, 255),     # #E1F5FF
            "col_cursor2": rgb_to_reaper(0, 212, 255),      # #00D4FF
            "col_marker": rgb_to_reaper(0, 212, 255),       # #00D4FF
            "col_region": rgb_to_reaper(245, 166, 35),      # #F5A623
            "arrange_vgrid": rgb_to_reaper(48, 53, 62),     # #30353E
        },
    },
    {
        "src_zip": "ReaFull PT Classic.ReaperThemeZip",
        "out_zip": "ReaPTC.ReaperThemeZip",
        "theme_name": "ReaPTC",
        "colors": {
            "col_main_bg2": rgb_to_reaper(66, 70, 77),      # #42464D
            "col_main_text2": rgb_to_reaper(230, 236, 242), # #E6ECF2
            "col_arrangebg": rgb_to_reaper(134, 140, 149),  # #868C95
            "col_tl_bg": rgb_to_reaper(77, 82, 91),         # #4D525B
            "col_tr1_bg": rgb_to_reaper(184, 189, 196),     # #B8BDC4
            "col_tr2_bg": rgb_to_reaper(176, 182, 190),     # #B0B6BE
            "col_seltrack": rgb_to_reaper(24, 66, 112),     # #184270
            "col_seltrack2": rgb_to_reaper(30, 79, 133),    # #1E4F85
            "playcursor_color": rgb_to_reaper(0, 136, 184), # #0088B8
            "col_cursor": rgb_to_reaper(16, 24, 32),        # #101820
            "col_cursor2": rgb_to_reaper(0, 136, 184),      # #0088B8
            "col_marker": rgb_to_reaper(0, 122, 166),       # #007AA6
            "col_region": rgb_to_reaper(212, 130, 26),      # #D4821A
            "arrange_vgrid": rgb_to_reaper(116, 122, 132),  # #747A84
        },
    },
]

OBSOLETE_ZIPS = [
    "ReaFull Dark.ReaperThemeZip",
    "ReaFull Gray.ReaperThemeZip",
    "ReaFull Light.ReaperThemeZip",
    "ReaFull PT Dark.ReaperThemeZip",
    "ReaFull PT Classic.ReaperThemeZip",
]


def is_toolbar_asset(filename: str) -> bool:
    low = filename.lower()
    if not low.endswith(".png"):
        return False
    return (
        low.startswith("toolbar_")
        or low.startswith("animation_toolbar_")
        or low == "composite_toolbar_overlay.png"
    )


def collect_icon_superset(themes_dir: Path) -> dict:
    """Collect 1x, 150/, and 200/ toolbar icon bytes from all existing theme archives."""
    pool = {"1x": {}, "150": {}, "200": {}}
    # Prefer PT Dark / PT Classic / Pro ordering so richer icons win first
    zips = sorted(themes_dir.glob("*.ReaperThemeZip"), key=lambda p: ("PT" not in p.name, p.name))
    for zp in zips:
        with zipfile.ZipFile(zp, "r") as zf:
            for member in zf.namelist():
                if member.endswith("/"):
                    continue
                parts = member.split("/")
                fname = parts[-1]
                if not is_toolbar_asset(fname):
                    continue
                if len(parts) >= 3 and parts[1] in ("150", "200"):
                    bucket = parts[1]
                elif len(parts) <= 2:
                    bucket = "1x"
                else:
                    continue
                if fname not in pool[bucket]:
                    pool[bucket][fname] = zf.read(member)
    return pool


def enhance_theme_file(content: str, spec: dict) -> str:
    keys_to_set = {"ui_img": spec["theme_name"]}
    for k, v in spec["colors"].items():
        keys_to_set[k] = str(v)

    seen = set()
    out_lines = []
    for line in content.splitlines():
        if "=" in line:
            k, _ = line.split("=", 1)
            k_trim = k.strip()
            if k_trim in keys_to_set:
                out_lines.append(f"{k_trim}={keys_to_set[k_trim]}")
                seen.add(k_trim)
                continue
        out_lines.append(line)

    for k, v in keys_to_set.items():
        if k not in seen:
            out_lines.append(f"{k}={v}")

    return "\n".join(out_lines) + "\n"


def enhance_rtconfig(content: str, spec: dict) -> str:
    out_lines = []
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("adjuster_script"):
            out_lines.append('adjuster_script "ReaFull_theme_adjuster.lua"')
        elif not stripped.startswith(";"):
            updated = (
                line.replace("ReaTools Ultimate V2.33", spec["theme_name"])
                .replace("ReaTools Ultimate", spec["theme_name"])
                .replace("ReaTools", spec["theme_name"])
                .replace("ReArtist", "ReaFull")
            )
            out_lines.append(updated)
        else:
            out_lines.append(line)
    return "\n".join(out_lines) + "\n"


def pick_primary_theme_file(temp_path: Path) -> Path:
    theme_files = sorted(temp_path.glob("*.ReaperTheme"))
    if not theme_files:
        raise FileNotFoundError("No .ReaperTheme file found inside archive")
    for tf in theme_files:
        if "ReaFull" in tf.name:
            return tf
    return theme_files[0]


def find_resource_folder(temp_path: Path, theme_text: str) -> Path:
    for line in theme_text.splitlines():
        if line.startswith("ui_img="):
            candidate = temp_path / line.split("=", 1)[1].strip()
            if candidate.is_dir():
                return candidate
    for rt in temp_path.rglob("rtconfig.txt"):
        return rt.parent
    raise FileNotFoundError("Could not locate theme image resource directory")


def unify_icons_in_folder(res_dir: Path, pool: dict) -> int:
    added = 0
    for fname, data in pool["1x"].items():
        target = res_dir / fname
        if not target.exists():
            target.write_bytes(data)
            added += 1

    for scale in ("150", "200"):
        scale_dir = res_dir / scale
        if scale_dir.is_dir():
            for fname, data in pool[scale].items():
                target = scale_dir / fname
                if not target.exists():
                    target.write_bytes(data)
                    added += 1
    return added


def sync_data_toolbar_icons(pool: dict) -> int:
    DATA_TOOLBAR_DIR.mkdir(parents=True, exist_ok=True)
    added = 0
    for fname, data in pool["1x"].items():
        if not fname.lower().startswith("toolbar_"):
            continue
        target = DATA_TOOLBAR_DIR / fname
        if not target.exists():
            target.write_bytes(data)
            added += 1
    return added


def build_theme(spec: dict, pool: dict, staging_dir: Path) -> Path:
    src_zip = THEMES_DIR / spec["src_zip"]
    if not src_zip.exists():
        raise FileNotFoundError(f"Missing source theme zip: {src_zip}")

    work_dir = Path(tempfile.mkdtemp(prefix=f"reafull_{spec['theme_name']}_"))
    try:
        with zipfile.ZipFile(src_zip, "r") as zf:
            zf.extractall(work_dir)

        primary_tf = pick_primary_theme_file(work_dir)
        theme_text = primary_tf.read_text(encoding="utf-8", errors="ignore")
        res_dir = find_resource_folder(work_dir, theme_text)

        # Write single clean <theme_name>.ReaperTheme and remove legacy duplicates
        enhanced_theme = enhance_theme_file(theme_text, spec)
        for old_tf in list(work_dir.glob("*.ReaperTheme")):
            old_tf.unlink()
        (work_dir / f"{spec['theme_name']}.ReaperTheme").write_text(enhanced_theme, encoding="utf-8")

        # Rename resource folder to <theme_name>
        target_res_dir = work_dir / spec["theme_name"]
        if res_dir != target_res_dir:
            if target_res_dir.exists():
                shutil.rmtree(target_res_dir)
            shutil.move(str(res_dir), str(target_res_dir))

        rtconfig = target_res_dir / "rtconfig.txt"
        if rtconfig.exists():
            rt_text = rtconfig.read_text(encoding="utf-8", errors="ignore")
            rtconfig.write_text(enhance_rtconfig(rt_text, spec), encoding="utf-8")

        icons_added = unify_icons_in_folder(target_res_dir, pool)

        staged_zip = staging_dir / spec["out_zip"]
        with zipfile.ZipFile(staged_zip, "w", zipfile.ZIP_DEFLATED) as out_zf:
            for fp in sorted(work_dir.rglob("*")):
                if fp.is_file():
                    out_zf.write(fp, fp.relative_to(work_dir))

        print(f"[+] Built {spec['out_zip']} (icons added: {icons_added})")
        return staged_zip
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


def main():
    if not THEMES_DIR.is_dir():
        raise SystemExit(f"Themes directory not found: {THEMES_DIR}")

    print("[*] Collecting unified toolbar icon superset across existing themes...")
    pool = collect_icon_superset(THEMES_DIR)
    print(f"    Pool sizes -> 1x: {len(pool['1x'])}, 150%: {len(pool['150'])}, 200%: {len(pool['200'])}")

    staging_dir = Path(tempfile.mkdtemp(prefix="reafull_themes_stage_"))
    try:
        built_zips = [build_theme(spec, pool, staging_dir) for spec in THEME_SPECS]

        # Validate all staged zips before modifying THEMES_DIR
        for zp in built_zips:
            assert zp.exists() and zp.stat().st_size > 100_000, f"Invalid staged zip: {zp}"
            with zipfile.ZipFile(zp, "r") as zf:
                assert zf.testzip() is None, f"Corrupt zip detected: {zp}"

        # Move built zips into place
        for zp in built_zips:
            shutil.move(str(zp), str(THEMES_DIR / zp.name))

        # Remove obsolete zips that are not one of the 4 outputs
        target_names = {s["out_zip"] for s in THEME_SPECS}
        for old_name in OBSOLETE_ZIPS:
            if old_name not in target_names:
                old_path = THEMES_DIR / old_name
                if old_path.exists():
                    old_path.unlink()
                    print(f"[-] Removed obsolete theme: {old_name}")

        data_added = sync_data_toolbar_icons(pool)
        print(f"[+] Synced {data_added} toolbar icons to Data/toolbar_icons/")
        print("[OK] Consolidated into 4 stylized ReaFull themes.")
    finally:
        shutil.rmtree(staging_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
