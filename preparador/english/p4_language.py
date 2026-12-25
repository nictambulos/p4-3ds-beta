#!/usr/bin/env python3
"""Install or restore a complete language pack without touching CVMs or saves."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time
import uuid
import zipfile

ROOT = Path(__file__).resolve().parents[2]
EN_HASHES = {
    "Persona4Port.3dsx": "6f8084de76afbd92e618df161cc7ceb176e16ad4cb600f36aeac6bad01cec0e6",
    "abajo.bin": "1950215cbc8fa2e09ad8ec55abfb8084caa8725344655646c318ba3f2d424cd7",
    "wiki.bin": "381dc95a12417398f9ca6c1287e92753d3bb596170b74d77db08d6619d2aad09",
    "tele.bin": "c37eee6cbe01065f33170de1c99325360d704caf5f9f7cbce168d45412fda85c",
}
EN_PREVIEW3_HASHES = {'Persona4Port.3dsx': '31a0fcec4059a068a256fa606f95fb18adde7df87eb0d9f176f61dfdbde9817d', 'abajo.bin': '1950215cbc8fa2e09ad8ec55abfb8084caa8725344655646c318ba3f2d424cd7', 'wiki.bin': '7fc2d17376e8c2408e455d019f5b848e296194282ad0637dfad40f9ad7c3c27d', 'tele.bin': '55c1529bbe4ce8361ddd472567129ed40f8fd3115d4bbd5d8cc662ee42a1f059'}
NAMES = {"en": tuple(EN_HASHES), "es": (*EN_HASHES, "e2.bin")}
MAGIC = {"Persona4Port.3dsx": b"3DSX", "abajo.bin": b"P4AB",
         "wiki.bin": b"WIK3", "tele.bin": b"P4TV"}
SPANISH_PROGRAM_SHA = "9ea56da4c00cddcc2bac3146157977ff5aa81f2f3e3fb35298e54475ab0eb9ff"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def port_dir(sd):
    sd = Path(sd).resolve()
    if not sd.is_dir():
        raise ValueError("Select an existing SD root or 3ds folder.")
    if sd.name.lower() == "persona4port":
        return sd
    return (sd if sd.name.lower() == "3ds" else sd / "3ds") / "Persona4Port"


def stage_pack(language, pack, stage):
    names = NAMES[language]
    pack = Path(pack)
    if pack.is_dir():
        folder = pack
        if (folder / "3ds" / "Persona4Port").is_dir():
            folder = folder / "3ds" / "Persona4Port"
        elif (folder / "Persona4Port").is_dir():
            folder = folder / "Persona4Port"
        for name in names:
            src = folder / name
            if name == "Persona4Port.3dsx" and language == "es" and not src.exists():
                src = ROOT / name
            if not src.is_file():
                raise ValueError("Missing pack file: " + name)
            shutil.copyfile(src, stage / name)
    elif pack.is_file() and zipfile.is_zipfile(pack):
        with zipfile.ZipFile(pack) as z:
            for name in names:
                matches = [n for n in (name, "Persona4Port/" + name,
                           "3ds/Persona4Port/" + name) if n in z.namelist()]
                if len(matches) != 1 or z.namelist().count(matches[0]) != 1:
                    raise ValueError("Missing or duplicate pack file: " + name)
                with z.open(matches[0]) as src, (stage / name).open("wb") as dst:
                    shutil.copyfileobj(src, dst, 1024 * 1024)
    else:
        raise ValueError("Pack must be a folder or ZIP.")
    for name in names:
        path = stage / name
        with path.open("rb") as f:
            head = f.read(4)
        if not head or (name in MAGIC and head != MAGIC[name]):
            raise ValueError("Invalid file header: " + name)
        if language == "es" and name == "Persona4Port.3dsx" and digest(path) != SPANISH_PROGRAM_SHA:
            raise ValueError("Spanish 3DSX does not match beta 18.")

    if language == "en":
        hashes = {name: digest(stage / name) for name in names}
        if hashes not in (EN_HASHES, EN_PREVIEW3_HASHES):
            raise ValueError("English pack checksum mismatch or mixed revisions.")


def replace_file(src, dest):
    fd, tmp = tempfile.mkstemp(prefix=".p4-", dir=dest.parent)
    os.close(fd)
    tmp = Path(tmp)
    try:
        shutil.copyfile(src, tmp)
        if digest(tmp) != digest(src):
            raise OSError("Copy verification failed: " + dest.name)
        os.replace(tmp, dest)
    finally:
        tmp.unlink(missing_ok=True)


def install(language, pack, sd):
    dest = port_dir(sd)
    if not dest.is_dir():
        raise ValueError("Prepare the SD first. Persona4Port folder was not found.")
    with tempfile.TemporaryDirectory(prefix=".p4-stage-", dir=dest) as tmp:
        stage = Path(tmp)
        stage_pack(language, pack, stage)
        names = NAMES[language]
        for name in names:
            if (dest / name).is_symlink() or ((dest / name).exists() and not (dest / name).is_file()):
                raise ValueError("Refusing non-regular destination: " + name)
        backup = dest / ".p4-language-backups" / (time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:8])
        backup.mkdir(parents=True)
        records = {}
        for name in names:
            old = dest / name
            if old.exists():
                shutil.copyfile(old, backup / name)
                if digest(old) != digest(backup / name):
                    raise OSError("Backup verification failed: " + name)
            records[name] = {"existed": old.exists(), "original": digest(backup / name) if old.exists() else None, "installed": digest(stage / name)}
        manifest = {"language": language, "state": "prepared", "files": records}
        journal = backup / "manifest.json"
        journal.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        changed = []
        try:
            for name in names:
                replace_file(stage / name, dest / name)
                changed.append(name)
            manifest["state"] = "applied"
            journal.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        except BaseException:
            for name in reversed(changed):
                if records[name]["existed"]:
                    replace_file(backup / name, dest / name)
                else:
                    (dest / name).unlink(missing_ok=True)
            raise
    return backup


def restore(sd, backup=None, force=False):
    dest = port_dir(sd)
    root = dest / ".p4-language-backups"
    if backup is None:
        candidates = []
        if root.is_dir():
            for p in sorted(root.iterdir(), reverse=True):
                j = p / "manifest.json"
                if j.is_file() and json.loads(j.read_text(encoding="utf-8"))["state"] in ("applied", "prepared"):
                    candidates.append(p)
        if not candidates:
            raise ValueError("No language backup to restore.")
        backup = candidates[0]
    else:
        backup = Path(backup).resolve()
        if backup.parent != root.resolve():
            raise ValueError("Backup must be inside the language backup folder.")
    j = backup / "manifest.json"
    m = json.loads(j.read_text(encoding="utf-8"))
    if m["state"] not in ("applied", "prepared"):
        raise ValueError("This backup has already been restored.")
    files = m["files"]
    if set(files) - set(NAMES["es"]):
        raise ValueError("Invalid backup manifest.")
    for name, rec in files.items():
        current = dest / name
        if rec["existed"] and not (backup / name).is_file():
            raise ValueError("Missing backup: " + name)
        if rec["existed"] and digest(backup / name) != rec.get("original"):
            raise ValueError("Backup checksum mismatch: " + name)
        if current.is_symlink():
            raise ValueError("Refusing symlink: " + name)
        if not force and current.exists() and digest(current) != rec["installed"]:
            # A prepared transaction may have stopped before replacing this file.
            if not (m["state"] == "prepared" and rec["existed"] and digest(current) == digest(backup / name)):
                raise ValueError("File changed since installation: " + name)
    for name, rec in files.items():
        if rec["existed"]:
            replace_file(backup / name, dest / name)
        else:
            (dest / name).unlink(missing_ok=True)
    m["state"] = "restored"
    j.write_text(json.dumps(m, indent=2), encoding="utf-8")
    return backup


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("install")
    a.add_argument("--language", choices=NAMES, required=True)
    a.add_argument("--pack", type=Path, required=True)
    a.add_argument("--sd", type=Path, required=True)
    a = sub.add_parser("restore")
    a.add_argument("--sd", type=Path, required=True)
    a.add_argument("--backup", type=Path)
    a.add_argument("--force", action="store_true")
    args = p.parse_args()
    try:
        b = install(args.language, args.pack, args.sd) if args.command == "install" else restore(args.sd, args.backup, args.force)
        print("Backup:", b)
        return 0
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        print("Error:", exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
