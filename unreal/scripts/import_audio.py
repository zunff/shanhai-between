# Import the procedurally generated WAVs (assets/audio/*.wav) as SoundWave assets
# into /Game/Shanhai/Audio and configure looping for each one.
#
# Run (from anywhere):
#   UnrealEditor-Cmd.exe C:/code/driver/Shanhai.uproject -run=pythonscript ^
#       -script=C:/code/driver/unreal/scripts/import_audio.py -unattended -nosplash -nopause -stdout
#
# Or from the editor: Tools > Execute Python Script... > unreal/scripts/import_audio.py
#
# Assets produced (explicit mapping, one OK line per file):
#   engine_loop.wav     -> /Game/Shanhai/Audio/SW_Engine   looping=True
#   road_loop.wav       -> /Game/Shanhai/Audio/SW_Road     looping=True
#   horn.wav            -> /Game/Shanhai/Audio/SW_Horn     looping=False
#   canal_ambience.wav  -> /Game/Shanhai/Audio/SW_Canal    looping=True
#   oar_loop.wav        -> /Game/Shanhai/Audio/SW_Oar      looping=True
#   chime.wav           -> /Game/Shanhai/Audio/SW_Chime    looping=False
#   ui_click.wav        -> /Game/Shanhai/Audio/SW_Click    looping=False
#
# WAVs come from tools/audio/make_audio.py (16-bit PCM, mono, 32000 Hz).
# Existing assets are replaced (replace_existing=True, replace_existing_settings=True),
# the looping flag is applied *after* import, and the asset is saved again so the flag
# is persisted in the .uasset.  No Unreal build is required; this only runs editor Python.

import os
import sys
import time

import unreal

DEST_PATH = "/Game/Shanhai/Audio"

# (wav filename, SoundWave asset name, looping, short note).  Order = import order.
AUDIO_ITEMS = [
    ("engine_loop.wav", "SW_Engine", True, "heavy truck diesel idle/cruise bed"),
    ("road_loop.wav", "SW_Road", True, "tyre/road rumble + soft wind hiss"),
    ("horn.wav", "SW_Horn", False, "twin-tone truck air horn one-shot"),
    ("canal_ambience.wav", "SW_Canal", True, "Jiangnan canal water-town ambience"),
    ("oar_loop.wav", "SW_Oar", True, "gentle wooden-oar stroke loop (2 strokes)"),
    ("chime.wav", "SW_Chime", False, "C-pentatonic arrival / settlement chime"),
    ("ui_click.wav", "SW_Click", False, "soft wooden UI tick"),
]


def log(*parts):
    """One prefix for every line so stdout can be grepped for SHANHAI_AUDIO."""
    line = "SHANHAI_AUDIO " + " ".join(str(p) for p in parts)
    print(line)
    try:
        sys.stdout.flush()
    except Exception:
        pass
    try:
        unreal.log(line)          # also goes to the UE log file
    except Exception:
        pass


def _repo_root():
    """Locate the repo root (the folder that contains assets/audio) without relying on cwd."""
    candidates = []
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        candidates.append(os.path.abspath(os.path.join(here, "..", "..")))
    except Exception:
        pass
    try:
        # <repo>/unreal/Shanhai.uproject -> project_dir() is <repo>/unreal/
        proj = unreal.Paths.project_dir()
        candidates.append(os.path.abspath(os.path.join(proj, "..")))
    except Exception:
        pass
    candidates.append(r"C:\code\driver")

    for cand in candidates:
        if os.path.isdir(os.path.join(cand, "assets", "audio")):
            return cand.replace("\\", "/")
    return candidates[0].replace("\\", "/")


def _camel(stem):
    """engine_loop -> Engine, canal_ambience -> CanalAmbience (used for unlisted extras)."""
    cleaned = "".join(ch if ch.isalnum() else " " for ch in stem)
    words = [w for w in cleaned.split() if w]
    return "".join(w[:1].upper() + w[1:] for w in words)


def _collect_items(audio_dir, explicit):
    """Explicit list first, then any additional WAVs found in the folder (so *every* wav is imported)."""
    items = list(explicit)
    listed = {it[0].lower() for it in items}
    taken = {it[1] for it in items}
    extras = []
    try:
        names = sorted(os.listdir(audio_dir))
    except OSError as exc:
        log("WARN cannot list", audio_dir, repr(exc))
        names = []
    for fn in names:
        if not fn.lower().endswith(".wav") or fn.lower() in listed:
            continue
        stem = os.path.splitext(fn)[0]
        base = _camel(stem) or "Clip"
        asset_name = "SW_" + base
        suffix = 2
        while asset_name in taken:
            asset_name = "SW_%s%d" % (base, suffix)
            suffix += 1
        taken.add(asset_name)
        low = stem.lower()
        looping = ("loop" in low) or ("ambience" in low) or ("ambient" in low)
        extras.append((fn, asset_name, looping, "auto-mapped unlisted wav"))
        log("WARN unlisted wav", fn, "-> auto import as", asset_name, "looping=%s" % looping)
    return items + extras


def _find_imported_asset(asset_name, filename):
    """Return the imported SoundWave, tolerating an importer that used the file stem as its name."""
    dest = "%s/%s" % (DEST_PATH, asset_name)
    asset = unreal.load_asset(dest)
    if asset is not None:
        return asset, ""
    stem = os.path.splitext(filename)[0]
    if stem != asset_name:
        alt = unreal.load_asset("%s/%s" % (DEST_PATH, stem))
        if alt is not None:
            # Rename the auto-named asset to the agreed SW_<CamelName> name.
            renamed = unreal.EditorAssetLibrary.rename_asset("%s/%s" % (DEST_PATH, stem), dest)
            if renamed:
                return unreal.load_asset(dest), "renamed %s -> %s" % (stem, asset_name)
            log("WARN could not rename", stem, "to", asset_name)
    return None, ""


def _import_one(at, filepath, asset_name, looping):
    """Import/overwrite one SoundWave, set its looping flag, save it, and verify."""
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", filepath)
    task.set_editor_property("destination_path", DEST_PATH)
    task.set_editor_property("destination_name", asset_name)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("replace_existing_settings", True)   # overwrite old looping/settings too
    task.set_editor_property("save", True)
    try:
        task.set_editor_property("factory", unreal.SoundFactory())
    except Exception as exc:
        # The .wav extension normally selects SoundFactory automatically anyway.
        log("WARN SoundFactory not set for", asset_name, repr(exc))

    at.import_asset_tasks([task])

    asset, rename_note = _find_imported_asset(asset_name, os.path.basename(filepath))
    if asset is None:
        raise RuntimeError("import produced no asset at %s/%s" % (DEST_PATH, asset_name))
    if rename_note:
        log("NOTE", rename_note)

    cls_name = ""
    try:
        cls_name = str(asset.get_class().get_name())
    except Exception:
        try:
            cls_name = str(asset.get_class().get_name()) if hasattr(asset, "get_class") else ""
        except Exception:
            cls_name = ""
    if cls_name != "SoundWave":
        raise RuntimeError("expected a SoundWave but got class %r" % (cls_name or "?"))

    # The importer cannot know whether a clip is a loop: set it explicitly, then save again.
    asset.set_editor_property("looping", bool(looping))
    saved = unreal.EditorAssetLibrary.save_loaded_asset(asset)
    if saved is False:
        raise RuntimeError("save_loaded_asset returned False for %s" % asset_name)

    # Read the flag back from the asset we just saved; fail loudly if it did not stick.
    try:
        looping_now = bool(asset.get_editor_property("looping"))
    except Exception as exc:
        raise RuntimeError("could not read back 'looping': %r" % (exc,))
    if looping_now != bool(looping):
        raise RuntimeError("looping readback %r != requested %r" % (looping_now, looping))

    return asset, looping_now


def main():
    t0 = time.time()
    root = _repo_root()
    audio_dir = os.path.join(root, "assets", "audio")
    log("START root=%s audio_dir=%s dest=%s" % (root, audio_dir.replace("\\", "/"), DEST_PATH))
    if not os.path.isdir(audio_dir):
        log("FAILED audio directory missing:", audio_dir)
        raise RuntimeError("SHANHAI_AUDIO audio directory missing: %s" % audio_dir)

    items = _collect_items(audio_dir, AUDIO_ITEMS)
    missing = [it for it in items if not os.path.isfile(os.path.join(audio_dir, it[0]))]
    for fn, asset_name, _loop, _note in missing:
        log("MISSING %s (%s) - run tools/audio/make_audio.py first" % (fn, asset_name))
    if missing:
        log("FAILED %d expected wav file(s) missing" % len(missing))
        raise RuntimeError("SHANHAI_AUDIO missing wav files: %s" % ", ".join(m[0] for m in missing))

    try:
        at = unreal.AssetToolsHelpers.get_asset_tools()
    except Exception as exc:
        log("FAILED cannot get AssetTools:", repr(exc))
        raise

    imported = []
    failed = []
    for fn, asset_name, looping, note in items:
        filepath = os.path.join(audio_dir, fn)
        t_one = time.time()
        try:
            asset, looping_now = _import_one(at, filepath, asset_name, looping)
            imported.append(asset_name)
            log("%s OK file=%s looping=%s bytes=%d time=%.1fs (%s)" % (
                asset_name, fn, "True" if looping_now else "False",
                os.path.getsize(filepath), time.time() - t_one, note))
        except Exception as exc:
            failed.append(asset_name)
            log("FAIL %s file=%s error=%r" % (asset_name, fn, exc))

    log("SUMMARY imported=%d failed=%d time=%.1fs dest=%s" % (
        len(imported), len(failed), time.time() - t0, DEST_PATH))
    if failed:
        log("FAILED %d asset(s): %s" % (len(failed), ", ".join(failed)))
        raise RuntimeError("SHANHAI_AUDIO FAILED: " + ", ".join(failed))

    log("ALL DONE imported=%d failed=0 dest=%s" % (len(imported), DEST_PATH))


if __name__ == "__main__":
    main()
