"""Build the one HD Map and Minimap download: by hand, Vortex or Kiln's Add Mod, stand-alone or with The Worst Map Mod.

Layout (since 1.3.0): everything of the mod in its own folder, greeneye/hd-map (DLL, manifest, icons and the pictures),
the Kiln settings entry without pictures in kiln/mods/worst-map-hd, the loader at the root. Kiln's Add Mod then finds
exactly two things, the Greeneye mod and its settings entry, and its launcher shows them as one row (settingsFor).
Pictures in any other greeneye folder would be read by Kiln as a third thing: an add-on of that other mod.

Sources: the stand-alone DLL from the map mod's build-hd.bat, the companion from kiln/build.ps1 (build/kiln), the day
pictures from build/kiln, the night pictures from HD_NIGHT_PAK (leave unset or empty for a zip without them), the loader
files from HD_LOADER_ZIP (a released Greeneye zip).

HD_8PX_PAK (tools/make_8px_file.py) builds the optional second download as well, HD-Map-8px: one picture file for the same
folder and a readme. Kiln takes a zip without a mod in it as an add-on of the mod whose folder it names, and puts it back
after every update of that mod.
"""
import hashlib
import json
import os
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

root = Path(__file__).resolve().parents[1]
stage = root / "build/kiln"
mapmod = Path(os.environ.get("HD_MAPMOD", r"C:\mods\enshrouded\UnlockMapMarkers"))
manifest = json.loads((stage / "kiln.mod.json").read_text())
native = json.loads((mapmod / "bin-hd/loader/mod.json").read_text())
version = manifest["version"]
if native["version"] != version:
    raise ValueError(f"hd-map {native['version']} and its Kiln entry {version} differ")
if native.get("kilnSharedFunctions") != "engine" or native["id"] != "hd-map":
    raise ValueError("hd-map mod.json")
if manifest.get("settingsFor") != {"engine": "greeneye", "id": native["id"]}:
    raise ValueError("kiln.mod.json settingsFor")
target = root / f"dist/HD-Map-{version}.zip"
loader_zip = Path(os.environ.get("HD_LOADER_ZIP", root / "dist/HD-Map-1.2.0.zip"))
night = os.environ.get("HD_NIGHT_PAK", "")

mod = "greeneye/" + native["id"] + "/"
kiln = "kiln/mods/" + manifest["id"] + "/"
entries = [  # (name in the zip, file on disk, magic)
    ("README.txt", root / f"nexus/README-{version}.txt", None),
    (mod + native["dll"], mapmod / "bin-hd/loader" / native["dll"], b"MZ"),
    (mod + "mod.json", mapmod / "bin-hd/loader/mod.json", None),
    (mod + "launcher-icon.png", mapmod / "hd/launcher-icon.png", b"\x89PNG"),
    (mod + "mod-icon.png", mapmod / "hd/mod-icon.png", b"\x89PNG"),
    (mod + "hdworld.pak", stage / "hdworld.pak", b"HDW2"),
    (mod + "hdzones.bin", stage / "hdzones.bin", b"HDZ1"),
]
if night:
    entries.append((mod + "hdworld_night.pak", Path(night), b"HDW2"))
for name in ["kiln.mod.json", manifest["entryAssembly"], "mod-icon.png", "launcher-icon.png",
             *(f"previews/{p.name}" for p in sorted((stage / "previews").glob("*.png")))]:
    entries.append((kiln + name, stage / name, None))
for name, path, magic in entries:
    with path.open("rb") as f:
        if magic and f.read(len(magic)) != magic:
            raise ValueError(name)

tmp = target.with_suffix(".tmp")
with ZipFile(tmp, "w", ZIP_DEFLATED, compresslevel=6) as out:
    with ZipFile(loader_zip) as base:  # the loader as released, byte for byte
        for name in ["LICENSE", "dbgcore.dll", "LINUX.txt", "dinput8-chain.ini.example"]:
            out.writestr(base.getinfo(name), base.read(name))
    for name, path, magic in entries:
        # (the pictures are JPEG inside: stored, not squeezed again)
        out.write(path, name, ZIP_STORED if name.endswith(".pak") else ZIP_DEFLATED)
with ZipFile(tmp) as check:
    if check.testzip():
        raise ValueError("zip")
    for name, path, magic in entries:
        with check.open(name) as src, path.open("rb") as original:
            if hashlib.file_digest(src, "sha256").digest() != hashlib.file_digest(original, "sha256").digest():
                raise ValueError(name)
    # nothing of this mod outside its two folders and the root (Kiln reads any other greeneye folder as an add-on)
    for name in check.namelist():
        if "/" in name and not name.startswith((mod, kiln)):
            raise ValueError(name)
tmp.replace(target)
print(target, target.stat().st_size, hashlib.file_digest(target.open("rb"), "sha256").hexdigest())

# What Kiln's Add Mod takes up to 0.2.0-dev.33.42, for the zip and for a file in it: the main download stays under it.
if target.stat().st_size > 512 << 20:
    raise ValueError(f"{target.name} is {target.stat().st_size - (512 << 20)} bytes past Kiln's 512 MiB")

fine = os.environ.get("HD_8PX_PAK", "")
if fine:
    extra = root / f"dist/HD-Map-8px-{version}.zip"
    tmp = extra.with_suffix(".tmp")
    with ZipFile(tmp, "w") as out:
        out.write(root / f"nexus/README-8px-{version}.txt", "README-HD-Map-8px.txt", ZIP_DEFLATED)
        out.write(fine, mod + "hdworld_8px.pak", ZIP_STORED)
    with ZipFile(tmp) as check, check.open(mod + "hdworld_8px.pak") as src, open(fine, "rb") as original:
        if hashlib.file_digest(src, "sha256").digest() != hashlib.file_digest(original, "sha256").digest():
            raise ValueError("8px")
    tmp.replace(extra)
    print(extra, extra.stat().st_size, hashlib.file_digest(extra.open("rb"), "sha256").hexdigest())

# For the GitHub release: what Kiln's update check reads
sys.path.insert(0, str(root.parent / "tools/kiln"))
from release_binding import binding
(root / "dist/kiln-release.json").write_text(json.dumps(binding(target), indent=1) + "\n", "utf-8", newline="\n")
