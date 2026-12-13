#!/usr/bin/env python3
"""
ReaFull Template & FXChain Hydrator / Path Repairer.

1. Repairs legacy `ReArtist` / `ReARTIST PRO` JSFX paths and Windows backslashes
   in TRACKIMGFN and <JS ...> chunks across TrackTemplates, ProjectTemplates, and root FXChains.
2. Generates 17 curated 100%-stock `.RfxChain` studio presets in `assets/FXChains/ReaFull Studio/`.
3. Hydrates every musical TrackTemplate (categories 00..15, leaving 16 Separators clean)
   and every ProjectTemplate (.rpp) with context- and genre-appropriate ReaFull stock
   Channel Strips, basic EQ, and essential dynamics/metering.
4. Verifies 100% JSFX path resolution on disk and balanced REAPER chunk structure.
"""

import argparse
import re
import sys
import uuid
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
EFFECTS_DIR = ASSETS_DIR / "Effects"
TRACK_TPL_DIR = ASSETS_DIR / "TrackTemplates"
PROJ_TPL_DIR = ASSETS_DIR / "ProjectTemplates"
FXCHAINS_DIR = ASSETS_DIR / "FXChains"
REAFULL_CHAINS_DIR = FXCHAINS_DIR / "ReaFull Studio"

DEFAULT_SLIDERS = " ".join(["-"] * 64)

# Verified case-sensitive stock ReaFull JSFX paths (relative to assets/Effects/)
MIX_CHAN   = "ReaFull Analog FX/Mixing & Summing/Mix-Chan/Mix-Chan (ReArtist Pro)"
MIX_BUS    = "ReaFull Analog FX/Mixing & Summing/Mix-Bus/Mix-Bus (ReArtist Pro)"
SUM_STRIP  = "ReaFull Analog FX/Mixing & Summing/Sum-Strip/Sum-Strip (ReArtist Pro)"
SUM_DESK   = "ReaFull Analog FX/Mixing & Summing/Sum-Desk/Sum-Desk (ReArtist Pro)"
ST_GUITAR  = "ReaFull Analog FX/Guitar & Bass/ST-Guitar/ST-Guitar (ReArtist Pro)"
ST_BASS    = "ReaFull Analog FX/Guitar & Bass/ST-Bass/ST-Bass (ReArtist Pro)"

PULSE_EQ   = "ReaFull Analog FX/EQ/Pulse-EQ/Pulse-EQ (ReArtist Pro)"
FAT_TAPE   = "ReaFull Analog FX/Drive & Saturation/Fat-Tape/Fat-Tape (ReArtist Pro)"
TUBE_PRE   = "ReaFull Analog FX/Drive & Saturation/Tube-Pre/Tube-Pre (ReArtist Pro)"
SOLID_BUS  = "ReaFull Analog FX/Compressors/SolidBus/SolidBus (ReArtist Pro)"
FET_76     = "ReaFull Analog FX/Compressors/FET-76/FET-76 (ReArtist Pro)"
OPTO_2A    = "ReaFull Analog FX/Compressors/Opto-2A/Opto-2A (ReArtist Pro)"
VCA_160    = "ReaFull Analog FX/Compressors/VCA-160/VCA-160 (ReArtist Pro)"
DISTRES    = "ReaFull Analog FX/Compressors/Distres/Distres (ReArtist Pro)"
VARI_MU    = "ReaFull Analog FX/Compressors/Vari-Mu/Vari-Mu (ReArtist Pro)"
TAPE_DLY   = "ReaFull Analog FX/Delay/Tape-Dly/Tape-Dly (ReArtist Pro)"
VU_TK      = "ReaFull Analog FX/Meters & Analysis/VU Meter/VU-TK (ReArtist Pro)"
VU_Z       = "ReaFull Analog FX/Meters & Analysis/VU Zeno/VU-Z (ReArtist Pro)"

D_EQ       = "ReaFull Digital FX/EQ/D-EQ/D-EQ (ReArtist Pro)"
D_REEQ     = "ReaFull Digital FX/EQ/D-ReEQ/D-ReEQ (ReArtist Pro).jsfx"
D_DYNEQ    = "ReaFull Digital FX/EQ/D-DynEQ/D-DynEQ (ReArtist Pro)"
D_COMP     = "ReaFull Digital FX/Compressors/D-Comp/Comp-C (ReArtist Pro)"
D_MSCOMP   = "ReaFull Digital FX/Compressors/D-MSComp/D-MSComp (ReArtist Pro)"
D_MULTI    = "ReaFull Digital FX/Compressors/D-Multi/D-Multi (ReArtist Pro)"
D_LIMIT    = "ReaFull Digital FX/Dynamics/D-Limit/D-Limit (ReArtist Pro)"
D_GATE     = "ReaFull Digital FX/Dynamics/D-Gate/D-Gate (ReArtist Pro)"
D_ESSER    = "ReaFull Digital FX/Dynamics/D-Esser/D-Esser (ReArtist Pro)"
D_NOISE    = "ReaFull Digital FX/Dynamics/D-Noise/D-Noise (ReArtist Pro)"
D_SHAPER   = "ReaFull Digital FX/Dynamics/D-Shaper/D-Shaper (ReArtist Pro)"
D_DELAY    = "ReaFull Digital FX/Delay/D-Delay/D-Delay  (ReArtist Pro)"
REFLEX_1   = "ReaFull Digital FX/Reverb/Reflex 1/Reflex 1 (ReArtist Pro)"
REFLEX_2   = "ReaFull Digital FX/Reverb/Reflex 2/Reflex 2 (ReArtist Pro)"
REFLEX_3   = "ReaFull Digital FX/Reverb/Reflex 3/Reflex 3 (ReArtist Pro)"
MOD_A      = "ReaFull Digital FX/Modulation/Module-A/Module-A (ReArtist Pro)"
T_METER    = "ReaFull Digital FX/Meters & Analysis/T-Meter/T-Meter (ReArtist Pro)"
T_PEAK     = "ReaFull Digital FX/Meters & Analysis/T-Peak/T-PEAK (ReArtist Pro)"
T_FFT      = "ReaFull Digital FX/Meters & Analysis/T-FFT/T-FFT.jsfx"
T_PHASE    = "ReaFull Digital FX/Meters & Analysis/T-Phase/T-Phase"
T_TOOL     = "ReaFull Digital FX/Utility/T-Tool/T-Tool (ReArtist Pro)"

ALL_STOCK_PLUGINS = [
    MIX_CHAN, MIX_BUS, SUM_STRIP, SUM_DESK, ST_GUITAR, ST_BASS,
    PULSE_EQ, FAT_TAPE, TUBE_PRE, SOLID_BUS, FET_76, OPTO_2A, VCA_160,
    DISTRES, VARI_MU, TAPE_DLY, VU_TK, VU_Z,
    D_EQ, D_REEQ, D_DYNEQ, D_COMP, D_MSCOMP, D_MULTI, D_LIMIT, D_GATE,
    D_ESSER, D_NOISE, D_SHAPER, D_DELAY, REFLEX_1, REFLEX_2, REFLEX_3,
    MOD_A, T_METER, T_PEAK, T_FFT, T_PHASE, T_TOOL,
]

# Legacy JSFX path repair mapping (normalized with '/')
LEGACY_JS_MAP = {
    "ReArtist Analog FX/Fat-Tape/Fat-Tape (ReArtist Pro)": FAT_TAPE,
    "ReArtist Analog FX/Mix-Bus/Mix-Bus (ReArtist Pro)": MIX_BUS,
    "ReArtist Analog FX/Mix-Chan/Mix-Chan (ReArtist Pro)": MIX_CHAN,
    "ReARTIST PRO/Mix-Chan/Mix-Chan (ReArtist Pro)": MIX_CHAN,
    "ReArtist Analog FX/Pulse-EQ/Pulse-EQ (ReArtist Pro)": PULSE_EQ,
    "ReArtist Analog FX/SolidBus/SolidBus (ReArtist Pro)": SOLID_BUS,
    "ReArtist Analog FX/Tube-Pre/Tube-Pre (ReArtist Pro)": TUBE_PRE,
    "ReArtist Analog FX/Vari-Mu/Vari-Mu (ReArtist Pro)": VARI_MU,
    "ReArtist Digital FX/D-Comp/Comp-C (ReArtist Pro)": D_COMP,
    "ReArtist Digital FX/D-DynEQ/D-DynEQ (ReArtist Pro)": D_DYNEQ,
    "ReArtist Digital FX/D-Limit/D-Limit (ReArtist Pro)": D_LIMIT,
    "ReArtist Digital FX/D-MSComp/D-MSComp (ReArtist Pro)": D_MSCOMP,
    "ReArtist Digital FX/D-Multi/D-Multi (ReArtist Pro)": D_MULTI,
    "ReArtist Digital FX/D-ReEQ/D-ReEQ (ReArtist Pro).jsfx": D_REEQ,
    "ReARTIST PRO/D-ReEQ/D-ReEQ (ReArtist Pro).jsfx": D_REEQ,
    "ReArtist Digital FX/D-Shaper/D-Shaper (ReArtist Pro)": D_SHAPER,
    "ReArtist Digital FX/T-Meter/T-Meter (ReArtist Pro)": T_METER,
    "ReARTIST PRO/T-Meter/T-Meter (ReArtist Pro)": T_METER,
    "ReArtist Digital FX/T-Peak/T-PEAK (ReArtist Pro)": T_PEAK,
    "ReARTIST PRO/T-Peak/T-PEAK (ReArtist Pro)": T_PEAK,
    "ReArtist Digital FX/T-Pink/T-Pink (ReArtist Pro)": "ReaFull Digital FX/Generators/T-Pink/T-Pink (ReArtist Pro)",
    "ReArtist Digital FX/T-Tone/T-Tone (ReArtist Pro)": "ReaFull Digital FX/Generators/T-Tone/T-Tone (ReArtist Pro)",
    "ReArtist Digital FX/T-Tool/T-Tool (ReArtist Pro)": T_TOOL,
    "ReARTIST PRO/VU Zeno/VU-Z (ReArtist Pro)": VU_Z,
}

STUDIO_CHAINS = {
    "ReaFull Analog Channel Strip.RfxChain": [MIX_CHAN, D_EQ],
    "ReaFull Drums Punch Strip.RfxChain": [MIX_CHAN, VCA_160, D_SHAPER, D_EQ],
    "ReaFull Drums Aggressive (Rock-Metal).RfxChain": [MIX_CHAN, D_GATE, DISTRES, D_EQ],
    "ReaFull Bass Strip.RfxChain": [ST_BASS, OPTO_2A, D_EQ],
    "ReaFull Guitar Strip.RfxChain": [ST_GUITAR, FET_76, D_EQ],
    "ReaFull Acoustic & Warmth Strip.RfxChain": [TUBE_PRE, MIX_CHAN, OPTO_2A, D_EQ],
    "ReaFull Vocal Pro Strip.RfxChain": [MIX_CHAN, D_ESSER, FET_76, OPTO_2A, D_EQ],
    "ReaFull Podcast & Voice Strip.RfxChain": [D_NOISE, D_GATE, MIX_CHAN, D_ESSER, D_COMP, D_LIMIT],
    "ReaFull Keys & Synth Strip.RfxChain": [MIX_CHAN, PULSE_EQ, D_COMP, D_EQ],
    "ReaFull Brass & Winds Strip.RfxChain": [MIX_CHAN, FET_76, D_DYNEQ, D_EQ],
    "ReaFull Strings & Orch Strip.RfxChain": [TUBE_PRE, MIX_CHAN, PULSE_EQ, OPTO_2A, D_EQ],
    "ReaFull Mix Bus Analog Glue.RfxChain": [MIX_BUS, SOLID_BUS, PULSE_EQ, FAT_TAPE, VU_TK],
    "ReaFull Mastering Chain.RfxChain": [D_REEQ, D_DYNEQ, VARI_MU, D_MSCOMP, D_LIMIT, T_METER],
    "ReaFull Reverb Aux (Hall).RfxChain": [D_EQ, REFLEX_2],
    "ReaFull Reverb Aux (Plate).RfxChain": [D_EQ, REFLEX_1],
    "ReaFull Tape Delay Aux.RfxChain": [D_EQ, TAPE_DLY],
    "ReaFull Monitor Metering.RfxChain": [T_METER, VU_TK, T_FFT, T_PHASE],
}

EQ_MARKERS = ("Pulse-EQ", "D-EQ", "D-ReEQ", "D-DynEQ", "ReaEQ")
METERING_ONLY_MARKERS = ("T-PEAK", "T-Meter", "VU-TK", "VU-Z", "T-FFT", "T-Phase")


def deterministic_guid(seed: str) -> str:
    return "{" + str(uuid.uuid5(uuid.NAMESPACE_URL, f"reafull:{seed}")).upper() + "}"


def render_js_entry(js_path: str, guid_seed: str, indent: str = "    ", include_fxid: bool = True) -> list[str]:
    bypass_line = f"{indent}BYPASS 0 0 0" if include_fxid else f"{indent}BYPASS 0 0"
    lines = [
        bypass_line,
        f'{indent}<JS "{js_path}" ""',
        f"{indent}  {DEFAULT_SLIDERS}",
        f"{indent}>",
    ]
    if include_fxid:
        lines.append(f"{indent}FXID {deterministic_guid(guid_seed)}")
    lines.append(f"{indent}WAK 0 0")
    return lines


def render_fx_chunk(tag: str, plugins: list[str], seed_prefix: str, base_indent: str = "  ") -> list[str]:
    inner_indent = base_indent + "  "
    lines = [f"{base_indent}<{tag}"]
    if tag == "FXCHAIN":
        lines.append(f"{inner_indent}WNDRECT 0 0 0 0")
    lines.extend([
        f"{inner_indent}SHOW 0",
        f"{inner_indent}LASTSEL 0",
        f"{inner_indent}DOCKED 0",
    ])
    for idx, p in enumerate(plugins):
        lines.extend(render_js_entry(p, f"{seed_prefix}:{idx}:{p}", indent=inner_indent, include_fxid=True))
    lines.append(f"{base_indent}>")
    return lines


def repair_legacy_lines(lines: list[str]) -> list[str]:
    out = []
    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith("TRACKIMGFN "):
            m = re.match(r'^(\s*TRACKIMGFN\s+)"([^"]+)"(.*)$', line)
            if m:
                fixed_img = m.group(2).replace("\\", "/")
                out.append(f'{m.group(1)}"{fixed_img}"{m.group(3)}')
                continue
        if stripped.startswith("<JS "):
            m = re.match(r'^(\s*<JS\s+)"([^"]+)"(.*)$', line)
            if m:
                raw_path = m.group(2).replace("\\", "/")
                fixed_path = LEGACY_JS_MAP.get(raw_path, raw_path)
                out.append(f'{m.group(1)}"{fixed_path}"{m.group(3)}')
                continue
            m_unq = re.match(r'^(\s*<JS\s+)(\S+)(.*)$', line)
            if m_unq:
                raw_path = m_unq.group(2).replace("\\", "/")
                fixed_path = LEGACY_JS_MAP.get(raw_path, raw_path)
                out.append(f'{m_unq.group(1)}"{fixed_path}"{m_unq.group(3)}')
                continue
        out.append(line)
    return out


def find_top_blocks(lines: list[str], start_idx: int, end_idx: int, target_tag: str) -> list[tuple[int, int]]:
    """Find [open_idx, close_idx] of immediate child chunks matching target_tag inside [start_idx, end_idx)."""
    results = []
    depth = 0
    cur_start = None
    for idx in range(start_idx, end_idx):
        s = lines[idx].strip()
        if s.startswith("<"):
            tag = s[1:].split(None, 1)[0]
            if depth == 0 and tag == target_tag:
                cur_start = idx
            depth += 1
        elif s == ">":
            depth -= 1
            if depth == 0 and cur_start is not None:
                results.append((cur_start, idx))
                cur_start = None
    return results


def choose_track_template_plugins(cat_name: str, file_stem: str, track_name: str) -> list[str]:
    cat = cat_name.lower()
    ctx = f"{file_stem} {track_name}".lower()

    if "00 default" in cat:
        if any(k in ctx for k in ("mixbus", "bus", "stem", "comp bus")):
            return [MIX_BUS, SOLID_BUS, PULSE_EQ, VU_TK]
        if any(k in ctx for k in ("aux", "fx ")):
            return [D_EQ, REFLEX_2]
        if any(k in ctx for k in ("folder", "phones")):
            return [MIX_CHAN, T_TOOL]
        return [MIX_CHAN, D_EQ]

    if "01 electronic" in cat:
        if any(k in ctx for k in ("sub", "bass")):
            return [ST_BASS, VCA_160, D_EQ]
        if any(k in ctx for k in ("beat", "drum", "perc", "loop")):
            return [MIX_CHAN, D_SHAPER, VCA_160, D_EQ]
        return [MIX_CHAN, D_COMP, D_EQ]

    if "02 drums" in cat:
        if any(k in ctx for k in ("kick", "sub", "bassdrum")):
            return [MIX_CHAN, D_GATE, VCA_160, D_EQ]
        if any(k in ctx for k in ("snr", "snare", "tom")):
            return [MIX_CHAN, D_GATE, FET_76, D_SHAPER, D_EQ]
        if any(k in ctx for k in ("oh", "hh", "hihat", "room", "amb", "cymb", "ride", "crash")):
            return [MIX_CHAN, PULSE_EQ, SOLID_BUS, D_EQ]
        return [MIX_CHAN, VCA_160, D_EQ]

    if "03 percussion" in cat:
        return [MIX_CHAN, D_SHAPER, D_COMP, D_EQ]

    if "04 bass" in cat:
        if any(k in ctx for k in ("ac", "upright", "contra", "double", "guitarron")):
            return [TUBE_PRE, ST_BASS, OPTO_2A, D_EQ]
        return [ST_BASS, OPTO_2A, D_EQ]

    if "05 ac guitars" in cat:
        return [TUBE_PRE, MIX_CHAN, OPTO_2A, D_EQ]

    if "06 el guitars" in cat:
        return [ST_GUITAR, FET_76, D_EQ]

    if "07 keyboard" in cat:
        return [MIX_CHAN, PULSE_EQ, OPTO_2A, D_EQ]

    if "08 brass" in cat:
        return [MIX_CHAN, FET_76, D_DYNEQ, D_EQ]

    if "09 winds" in cat:
        return [TUBE_PRE, MIX_CHAN, OPTO_2A, D_EQ]

    if "10 strings" in cat:
        return [TUBE_PRE, MIX_CHAN, PULSE_EQ, OPTO_2A, D_EQ]

    if "11 vocals" in cat:
        return [MIX_CHAN, D_ESSER, FET_76, OPTO_2A, D_EQ]

    if "12 video post" in cat:
        return [D_NOISE, MIX_CHAN, D_DYNEQ, D_LIMIT]

    if "13 podcasting" in cat:
        return [D_NOISE, D_GATE, MIX_CHAN, D_ESSER, D_COMP, D_LIMIT]

    if "14 fx" in cat:
        if any(k in ctx for k in ("dly", "delay", "echo", "slap", "tape")):
            return [D_EQ, TAPE_DLY]
        if "plate" in ctx:
            return [D_EQ, REFLEX_1]
        if any(k in ctx for k in ("room", "short", "amb")):
            return [D_EQ, REFLEX_3]
        if any(k in ctx for k in ("mod", "chorus", "flang", "phase", "pitch", "double")):
            return [D_EQ, MOD_A]
        if any(k in ctx for k in ("para", "comp", "crush", "ny")):
            return [MIX_CHAN, DISTRES]
        return [D_EQ, REFLEX_2]

    if "15 stems" in cat:
        return [MIX_BUS, SOLID_BUS, PULSE_EQ, FAT_TAPE, VU_TK]

    return [MIX_CHAN, D_EQ]


def choose_project_track_plugins(project_name: str, track_name: str, lean_mode: bool = False) -> list[str] | None:
    p_low = project_name.lower()
    t_low = track_name.lower()

    if not t_low.strip() or any(k in t_low for k in ("separator", "---", "===", "spacer")):
        return None

    is_analog = "analog" in p_low
    is_heavy = any(k in p_low for k in ("metal", "hard rock", "rock", "stoner"))
    is_latin_warm = any(k in p_low for k in ("jazz", "blues", "bolero", "salsa", "ranchera", "mariachi", "popular", "mexican"))
    is_elec = any(k in p_low for k in ("electronic", "urban"))

    # Buses & Stems
    if any(k in t_low for k in ("bus", "stem", "mix trk", "mixbus", "master fx")):
        if lean_mode:
            return [MIX_BUS, SOLID_BUS, D_EQ]
        return [MIX_BUS, SOLID_BUS, PULSE_EQ, FAT_TAPE, VU_TK] if is_analog else [MIX_BUS, SOLID_BUS, D_EQ, VU_TK]

    # Aux FX Sends
    if any(k in t_low for k in ("dly", "delay", "echo")):
        return [D_EQ, TAPE_DLY if is_analog else D_DELAY]
    if any(k in t_low for k in ("rev", "verb", "plate", "hall", "room", "fx ", "aux")):
        return [D_EQ, REFLEX_2]

    # Bass
    if any(k in t_low for k in ("bass", "sub", "808", "guitarron", "tololoche", "bajo")):
        if lean_mode:
            return [ST_BASS, D_EQ]
        if is_heavy:
            return [ST_BASS, VCA_160, D_EQ]
        if is_latin_warm and any(k in t_low for k in ("guitarron", "contra", "upright", "tololoche")):
            return [TUBE_PRE, ST_BASS, OPTO_2A, D_EQ]
        return [ST_BASS, OPTO_2A, D_EQ]

    # Electric Guitars
    if any(k in t_low for k in ("elgtr", "el gtr", "gtr dist", "rhythm gtr", "lead gtr", "solo gtr", "clean gtr", "crunch", "amp", "guit")):
        if any(k in t_low for k in ("ac", "nylon", "steel", "vihuela", "requinto", "b.quinto", "quinto", "jarana")):
            return [MIX_CHAN, D_EQ] if lean_mode else [TUBE_PRE, MIX_CHAN, OPTO_2A, D_EQ]
        return [ST_GUITAR, D_EQ] if lean_mode else [ST_GUITAR, FET_76, D_EQ]

    # Acoustic / Latin Plucked Strings
    if any(k in t_low for k in ("acgtr", "nylon", "steel", "vihuela", "requinto", "b.quinto", "harp", "arpa", "tres")):
        return [MIX_CHAN, D_EQ] if lean_mode else [TUBE_PRE, MIX_CHAN, OPTO_2A, D_EQ]

    # Drums
    if any(k in t_low for k in ("kick", "bassdrum", "subkick", "snr", "snare", "tom", "hihat", "hh", "oh", "overhead", "drum", "clap", "edrum", "brush")):
        if lean_mode:
            return [MIX_CHAN, VCA_160, D_EQ]
        if is_heavy:
            if any(k in t_low for k in ("oh", "hh", "hihat", "room", "cymb")):
                return [MIX_CHAN, PULSE_EQ, SOLID_BUS, D_EQ]
            return [MIX_CHAN, D_GATE, DISTRES, D_EQ]
        if is_elec:
            return [MIX_CHAN, D_SHAPER, VCA_160, D_EQ]
        return [MIX_CHAN, VCA_160, D_EQ]

    # Percussion
    if any(k in t_low for k in ("conga", "tumba", "bongo", "timbal", "cencerro", "shaker", "maraca", "clave", "guiro", "perc", "tamb", "cajon")):
        return [MIX_CHAN, D_EQ] if lean_mode else [MIX_CHAN, D_SHAPER, D_COMP, D_EQ]

    # Vocals / Choir / Podcast
    if any(k in t_low for k in ("vox", "voc", "lead", "backing", "choir", "coro", "voice", "voz", "rap", "podcast")):
        if lean_mode:
            return [MIX_CHAN, D_EQ]
        if is_latin_warm:
            return [TUBE_PRE, MIX_CHAN, D_ESSER, OPTO_2A, D_EQ]
        return [MIX_CHAN, D_ESSER, FET_76, OPTO_2A, D_EQ]

    # Brass / Winds
    if any(k in t_low for k in ("tromp", "tromb", "sax", "brass", "horn", "flute", "flauta", "clar")):
        return [MIX_CHAN, D_EQ] if lean_mode else [MIX_CHAN, FET_76, D_DYNEQ, D_EQ]

    # Strings / Violin
    if any(k in t_low for k in ("violin", "viola", "cello", "string", "orch")):
        return [MIX_CHAN, D_EQ] if lean_mode else [TUBE_PRE, MIX_CHAN, PULSE_EQ, OPTO_2A, D_EQ]

    # Keys / Synth / Piano
    if any(k in t_low for k in ("piano", "key", "rhodes", "organ", "synth", "pad", "arp", "accord", "acord")):
        return [MIX_CHAN, D_EQ] if lean_mode else [MIX_CHAN, PULSE_EQ, D_COMP, D_EQ]

    # Default musical channel strip
    if is_analog and not lean_mode:
        return [MIX_CHAN, FAT_TAPE, D_EQ]
    return [MIX_CHAN, D_EQ]


def extract_track_name(track_lines: list[str]) -> str:
    for line in track_lines:
        m = re.match(r'^\s*NAME\s+"([^"]*)"', line)
        if m:
            return m.group(1)
    return ""


def set_fx_enabled_line(track_lines: list[str]) -> list[str]:
    out = []
    replaced = False
    for line in track_lines:
        if not replaced and re.match(r"^\s*FX\s+\d+\s*$", line):
            indent = line[:len(line) - len(line.lstrip())]
            out.append(f"{indent}FX 1")
            replaced = True
        else:
            out.append(line)
    return out


def hydrate_track_block(track_lines: list[str], desired_plugins: list[str] | None, seed_prefix: str, preserve_rich_chain: bool) -> list[str]:
    if not desired_plugins:
        return track_lines

    indent = track_lines[0][:len(track_lines[0]) - len(track_lines[0].lstrip())]
    child_indent = indent + "  "

    # Find immediate <FXCHAIN inside track_lines[1:-1]
    fx_blocks = find_top_blocks(track_lines, 1, len(track_lines) - 1, "FXCHAIN")
    if fx_blocks:
        fs, fe = fx_blocks[0]
        chain_slice = track_lines[fs:fe + 1]
        js_matches = [ln for ln in chain_slice if ln.lstrip().startswith("<JS ")]
        has_non_meter = any(
            not any(m in ln for m in METERING_ONLY_MARKERS)
            for ln in js_matches
        )
        if preserve_rich_chain and has_non_meter:
            # Keep existing calibrated chain, ensure an EQ is present
            has_eq = any(any(eq in ln for eq in EQ_MARKERS) for ln in js_matches)
            if not has_eq:
                eq_entry = render_js_entry(D_EQ, f"{seed_prefix}:append_eq", indent=child_indent + "  ", include_fxid=True)
                new_chain = chain_slice[:-1] + eq_entry + [chain_slice[-1]]
                updated = track_lines[:fs] + new_chain + track_lines[fe + 1:]
                return set_fx_enabled_line(updated)
            return set_fx_enabled_line(track_lines)
        else:
            # Replace empty or metering-only FXCHAIN
            new_chain = render_fx_chunk("FXCHAIN", desired_plugins, seed_prefix, base_indent=child_indent)
            updated = track_lines[:fs] + new_chain + track_lines[fe + 1:]
            return set_fx_enabled_line(updated)
    else:
        # Insert FXCHAIN right before closing '>'
        new_chain = render_fx_chunk("FXCHAIN", desired_plugins, seed_prefix, base_indent=child_indent)
        updated = track_lines[:-1] + new_chain + [track_lines[-1]]
        return set_fx_enabled_line(updated)


def process_track_blocks_in_lines(lines: list[str], start_idx: int, end_idx: int, selector_fn, seed_base: str, preserve_rich: bool) -> list[str]:
    track_spans = find_top_blocks(lines, start_idx, end_idx, "TRACK")
    if not track_spans:
        return lines

    out = []
    cursor = 0
    for idx, (ts, te) in enumerate(track_spans):
        out.extend(lines[cursor:ts])
        t_lines = lines[ts:te + 1]
        t_name = extract_track_name(t_lines)
        desired = selector_fn(t_name, idx)
        out.extend(hydrate_track_block(t_lines, desired, f"{seed_base}:trk{idx}", preserve_rich))
        cursor = te + 1
    out.extend(lines[cursor:])
    return out


def generate_studio_fxchains() -> int:
    REAFULL_CHAINS_DIR.mkdir(parents=True, exist_ok=True)
    count = 0
    for fname, plugins in STUDIO_CHAINS.items():
        lines = []
        for idx, p in enumerate(plugins):
            lines.extend(render_js_entry(p, f"chain:{fname}:{idx}:{p}", indent="", include_fxid=False))
        (REAFULL_CHAINS_DIR / fname).write_text("\n".join(lines) + "\n", encoding="utf-8")
        count += 1
    return count


def repair_root_fxchains() -> int:
    repaired = 0
    for fp in sorted(FXCHAINS_DIR.glob("*.RfxChain")):
        raw = fp.read_text(encoding="utf-8", errors="ignore")
        lines = raw.splitlines()
        fixed = repair_legacy_lines(lines)
        if fixed != lines:
            fp.write_text("\n".join(fixed) + "\n", encoding="utf-8")
            repaired += 1
    return repaired


def hydrate_track_templates() -> tuple[int, int]:
    hydrated = 0
    skipped_sep = 0
    for fp in sorted(TRACK_TPL_DIR.rglob("*.RTrackTemplate")):
        cat_name = fp.parent.name
        raw = fp.read_text(encoding="utf-8", errors="ignore")
        lines = repair_legacy_lines(raw.splitlines())

        if "16 separators" in cat_name.lower():
            fp.write_text("\n".join(lines) + "\n", encoding="utf-8")
            skipped_sep += 1
            continue

        def pick_plugins(track_name: str, _idx: int) -> list[str]:
            return choose_track_template_plugins(cat_name, fp.stem, track_name)

        updated = process_track_blocks_in_lines(
            lines, 0, len(lines), pick_plugins, f"tt:{cat_name}/{fp.name}", preserve_rich=False
        )
        fp.write_text("\n".join(updated) + "\n", encoding="utf-8")
        hydrated += 1
    return hydrated, skipped_sep


def hydrate_project_templates() -> int:
    count = 0
    for fp in sorted(PROJ_TPL_DIR.glob("*.rpp")):
        raw = fp.read_text(encoding="utf-8", errors="ignore")
        lines = repair_legacy_lines(raw.splitlines())

        # Find <REAPER_PROJECT boundaries
        proj_spans = find_top_blocks(lines, 0, len(lines), "REAPER_PROJECT")
        if not proj_spans:
            fp.write_text("\n".join(lines) + "\n", encoding="utf-8")
            continue
        ps, pe = proj_spans[0]

        name_low = fp.name.lower()
        is_default = (name_low == "default.rpp")
        is_mastering = ("aaa mastering" in name_low)
        is_lean = ("full tracks project" in name_low)
        is_analog = ("analog" in name_low)

        if not is_default and not is_mastering:
            def pick_plugins(track_name: str, _idx: int) -> list[str] | None:
                return choose_project_track_plugins(fp.stem, track_name, lean_mode=is_lean)

            lines = process_track_blocks_in_lines(
                lines, ps + 1, pe, pick_plugins, f"pt:{fp.name}", preserve_rich=True
            )
            # Re-locate project span after track insertions
            proj_spans = find_top_blocks(lines, 0, len(lines), "REAPER_PROJECT")
            ps, pe = proj_spans[0]

        # Ensure Master Bus FX exists on genre projects (and clean metering on Default)
        master_spans = find_top_blocks(lines, ps + 1, pe, "MASTERFXLIST")
        master_plugins = (
            [T_METER] if is_default else (
                [MIX_BUS, SOLID_BUS, PULSE_EQ, D_LIMIT, T_METER] if is_analog
                else [MIX_BUS, SOLID_BUS, D_EQ, D_LIMIT, T_METER]
            )
        )
        if not is_mastering:
            if master_spans:
                ms, me = master_spans[0]
                m_slice = lines[ms:me + 1]
                has_js = any(ln.lstrip().startswith("<JS ") for ln in m_slice)
                if not has_js:
                    new_m = render_fx_chunk("MASTERFXLIST", master_plugins, f"pt:{fp.name}:master", base_indent="  ")
                    lines = lines[:ms] + new_m + lines[me + 1:]
            else:
                # Insert right before first <TRACK or at end of REAPER_PROJECT
                trk_spans = find_top_blocks(lines, ps + 1, pe, "TRACK")
                insert_at = trk_spans[0][0] if trk_spans else pe
                new_m = render_fx_chunk("MASTERFXLIST", master_plugins, f"pt:{fp.name}:master", base_indent="  ")
                lines = lines[:insert_at] + new_m + lines[insert_at:]

        fp.write_text("\n".join(lines) + "\n", encoding="utf-8")
        count += 1
    return count


def check_chunk_balance(lines: list[str], path: Path) -> None:
    depth = 0
    for idx, line in enumerate(lines, 1):
        s = line.strip()
        if s.startswith("<"):
            depth += 1
        elif s == ">":
            depth -= 1
            if depth < 0:
                raise AssertionError(f"Unbalanced '>' at {path}:{idx}")
    if depth != 0:
        raise AssertionError(f"Unclosed '<' chunks (depth={depth}) in {path}")


def verify_all() -> None:
    # 1. Verify base stock paths exist on disk
    for rel in ALL_STOCK_PLUGINS:
        if not (EFFECTS_DIR / rel).is_file():
            raise AssertionError(f"Stock JSFX missing on disk: {EFFECTS_DIR / rel}")

    # 2. Verify all TrackTemplates, ProjectTemplates, and ReaFull Studio + root FXChains
    checked_files = 0
    total_js_refs = 0

    targets = (
        list(sorted(TRACK_TPL_DIR.rglob("*.RTrackTemplate")))
        + list(sorted(PROJ_TPL_DIR.glob("*.rpp")))
        + list(sorted(REAFULL_CHAINS_DIR.glob("*.RfxChain")))
        + list(sorted(FXCHAINS_DIR.glob("*.RfxChain")))
    )

    for fp in targets:
        raw = fp.read_text(encoding="utf-8", errors="ignore")
        lines = raw.splitlines()
        check_chunk_balance(lines, fp)
        checked_files += 1

        for ln_no, line in enumerate(lines, 1):
            s = line.strip()
            if s.startswith("TRACKIMGFN ") and "\\" in s:
                raise AssertionError(f"Windows backslash in TRACKIMGFN at {fp}:{ln_no}: {s}")
            if s.startswith("<JS "):
                m = re.match(r'^<JS\s+"([^"]+)"', s) or re.match(r'^<JS\s+(\S+)', s)
                if not m:
                    raise AssertionError(f"Malformed <JS line at {fp}:{ln_no}: {s}")
                rel = m.group(1)
                if "\\" in rel or rel.startswith("ReArtist") or rel.startswith("ReARTIST"):
                    raise AssertionError(f"Legacy/Windows JS path at {fp}:{ln_no}: {rel}")
                if not (EFFECTS_DIR / rel).is_file():
                    raise AssertionError(f"Missing JSFX target at {fp}:{ln_no}: {rel}")
                total_js_refs += 1

    # 3. Verify every musical TrackTemplate (00..15) has at least 1 JSFX
    for fp in sorted(TRACK_TPL_DIR.rglob("*.RTrackTemplate")):
        if "16 separators" in fp.parent.name.lower():
            continue
        txt = fp.read_text(encoding="utf-8", errors="ignore")
        if "<JS " not in txt:
            raise AssertionError(f"TrackTemplate has no JSFX chain: {fp}")

    print(f"[OK] Verified {checked_files} template/chain files, {total_js_refs} JSFX references (100% resolved, balanced chunks, 0 legacy/Windows paths).")


def main() -> None:
    parser = argparse.ArgumentParser(description="Hydrate ReaFull templates & FXChains with 100% stock DSP.")
    parser.add_argument("--verify", action="store_true", help="Only verify existing files without modifying.")
    args = parser.parse_args()

    if not args.verify:
        studio_cnt = generate_studio_fxchains()
        repaired_cnt = repair_root_fxchains()
        tt_cnt, sep_cnt = hydrate_track_templates()
        pt_cnt = hydrate_project_templates()
        print(f"[+] Generated {studio_cnt} stock FXChains in FXChains/ReaFull Studio/")
        print(f"[+] Repaired {repaired_cnt} root FXChains")
        print(f"[+] Hydrated {tt_cnt} TrackTemplates (kept {sep_cnt} Separators FX-free)")
        print(f"[+] Hydrated/repaired {pt_cnt} ProjectTemplates")

    verify_all()


if __name__ == "__main__":
    main()
