"""Build the optional Kiln download from the unmodified standalone release."""
import hashlib
import json
from pathlib import Path
import shutil
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parents[1]
stage = root / "build/kiln"
manifest = json.loads((stage / "kiln.mod.json").read_text())
version = manifest["version"]
source = root / f"dist/hd-map-addon-{version}.zip"
target = root / f"dist/hd-map-addon-kiln-{version}.zip"
prefix = "kiln/mods/" + manifest["id"] + "/"
files = ["kiln.mod.json", manifest["entryAssembly"], "mod-icon.png", "launcher-icon.png", *(f"previews/{p.name}" for p in sorted((stage / "previews").glob("*.png")))]
with ZipFile(source) as base:
    for name, magic in [("hdworld.pak", b"HDW2"), ("hdzones.bin", b"HDZ1")]:
        with base.open("greeneye/unlock-map-markers/" + name) as src:
            if src.read(4) != magic:
                raise ValueError(name)
            with (stage / name).open("wb") as out:
                out.write(magic)
                shutil.copyfileobj(src, out, 1024 * 1024)
        files.append(name)

tmp = target.with_suffix(".tmp")
with ZipFile(tmp, "w", ZIP_DEFLATED, compresslevel=1) as out:
    for name in files:
        out.write(stage / name, prefix + name)
with ZipFile(tmp) as check:
    for name in files:
        with check.open(prefix + name) as src, (stage / name).open("rb") as original:
            if hashlib.file_digest(src,"sha256").digest() != hashlib.file_digest(original,"sha256").digest():
                raise ValueError(name)
tmp.replace(target)
print(target)
