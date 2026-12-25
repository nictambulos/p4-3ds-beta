#!/usr/bin/env python3
"""English front end for the existing Persona 4 port preparer."""
import argparse
import ftplib
import getpass
import os
from pathlib import Path, PurePosixPath
import ssl
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FILES = ("Persona4Port.3dsx", "DATA.CVM", "BTL.CVM", "BGM.CVM", "ENV.CVM")


def remote_parts(path):
    p = PurePosixPath(path)
    if not p.is_absolute() or ".." in p.parts or "\\" in path or "\r" in path or "\n" in path:
        raise ValueError("Use an absolute FTP path without .. or backslashes.")
    return p.parts[1:]


def upload(folder, host, port, user, password, remote, tls=False, overwrite=False, program_only=False):
    parts = remote_parts(remote)
    names = FILES[:1] if program_only else FILES[1:] + FILES[:1]
    for name in names:
        if not (folder / name).is_file():
            raise FileNotFoundError(folder / name)
    client = ftplib.FTP_TLS(context=ssl.create_default_context()) if tls else ftplib.FTP()
    try:
        client.connect(host, port, timeout=60)
        client.login(user, password)
        if tls:
            client.prot_p()
        client.cwd("/")
        for part in parts:
            try:
                client.cwd(part)
            except ftplib.error_perm:
                client.mkd(part)
                client.cwd(part)
        # Listing first prevents accidental replacement of existing files.
        existing = set(client.nlst())
        existing = {PurePosixPath(n).name for n in existing}
        if not overwrite and any(n in existing for n in names):
            raise FileExistsError("Remote files already exist. Use --overwrite to replace them.")
        for name in names:
            tmp = name + ".uploading"
            if tmp in existing:
                raise FileExistsError("A previous upload exists: " + tmp)
            print("Uploading", name, flush=True)
            with (folder / name).open("rb") as source:
                client.storbinary("STOR " + tmp, source, blocksize=1024 * 1024)
            client.rename(tmp, name)
    finally:
        client.close()


def main():
    parser = argparse.ArgumentParser(description="Prepare your own US Persona 4 PS2 ISO for the 3DS port.")
    parser.add_argument("iso", type=Path, help="Your SLUS-21782 .iso")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--output", type=Path, help="Local destination root (e.g. SD card or folder)")
    target.add_argument("--ftp", metavar="HOST", help="Upload to an FTP server after local preparation")
    target.add_argument("--ftps", metavar="HOST", help="Upload using explicit TLS with certificate verification")
    parser.add_argument("--port", type=int, default=21)
    parser.add_argument("--user", default="anonymous")
    parser.add_argument("--remote-dir", default="/3ds/Persona4Port")
    parser.add_argument("--overwrite", action="store_true", help="Allow replacement of remote files")
    parser.add_argument("--send-3dsx-only", action="store_true", help="Upload only the port executable")
    parser.add_argument("--program", type=Path, default=ROOT / "Persona4Port.3dsx")
    parser.add_argument("--builder", type=Path, default=ROOT / ("P4Preparar.exe" if os.name == "nt" else "p4preparar"))
    args = parser.parse_args()
    if args.send_3dsx_only and not (args.ftp or args.ftps):
        parser.error("--send-3dsx-only requires --ftp or --ftps")
    if not args.iso.is_file() or not args.program.is_file() or not args.builder.is_file():
        parser.error("ISO, program and native builder must all exist.")
    if args.ftp or args.ftps:
        remote_parts(args.remote_dir)
    def build(root):
        print("Preparing and checking files with the native builder...", flush=True)
        result = subprocess.run([str(args.builder.resolve()), str(args.iso.resolve()), str(root.resolve()),
                                 str(args.program.resolve())], capture_output=True, text=True, errors="replace")
        if result.returncode:
            print(result.stdout, result.stderr, file=sys.stderr)
            raise RuntimeError("Native builder failed. See its diagnostic output above.")
        print("Native preparation complete.", flush=True)
        folder = root / "3ds" / "Persona4Port"
        if not all((folder / n).is_file() for n in FILES):
            raise RuntimeError("The native builder did not produce all required files.")
        return folder
    try:
        if args.output:
            args.output.mkdir(parents=True, exist_ok=True)
            build(args.output)
            print("Ready:", args.output / "3ds" / "Persona4Port")
        else:
            if args.ftp:
                print("Warning: plain FTP sends credentials and data without encryption.")
            password = getpass.getpass("FTP password: ")
            with tempfile.TemporaryDirectory(prefix="p4-builder-") as tmp:
                folder = build(Path(tmp))
                upload(folder, args.ftps or args.ftp, args.port, args.user, password,
                       args.remote_dir, bool(args.ftps), args.overwrite, args.send_3dsx_only)
            print("Transfer complete.")
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError, ftplib.Error, EOFError) as exc:
        print("Error:", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
