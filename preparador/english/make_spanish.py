#!/usr/bin/env python3
"""Build the Spanish port from a compatible, user-supplied base 3DSX."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from make_english import DEPURA, P4_LOADER


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--zig", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--hd", action="store_true", help="Enable the smoothing setting")
    parser.add_argument("--fog-style", action="store_true", help="Enable experimental GPU fog shading")
    args = parser.parse_args()
    project, base, zig, output = (p.resolve() for p in
                                  (args.project, args.base, args.zig, args.output))
    if not base.is_file() or not zig.is_file():
        parser.error("The base 3DSX and Zig executable must exist.")
    with base.open("rb") as f:
        if f.read(4) != b"3DSX":
            parser.error("The base is not a 3DSX.")
    if output.exists():
        parser.error("Choose a new output filename.")
    with tempfile.TemporaryDirectory(prefix="p4-es-") as temp:
        stage = Path(temp)
        for folder in (project / "modulos").iterdir():
            if folder.is_dir():
                shutil.copytree(folder, stage / folder.name)
        if not (stage / "depura").exists():
            (stage / "depura").mkdir()
            for name, source in DEPURA.items():
                (stage / "depura" / name).write_text(source, encoding="utf-8")
        for name in ("fix.py", "patch.py", "lugares.py", "avisos.py", "slots.py"):
            text = (project / "parches" / name).read_text(encoding="utf-8")
            text = text.replace("'/ruta/al/proyecto/work'",
                                "str(__import__('pathlib').Path(__file__).parent)")
            if name == "patch.py":
                text = text.replace("D='/ruta/al/proyecto/'", "D=__import__('os').environ['P4_STAGE']+'/'")
                text = text.replace("Z=D+'zigdl/ziglang/zig'", "Z=__import__('os').environ['P4_ZIG']")
            (stage / name).write_text(text, encoding="utf-8")
        (stage / "p4.py").write_text(P4_LOADER, encoding="utf-8")
        env = dict(os.environ, P4_STAGE=str(stage), P4_ZIG=str(zig), P4_BASE=str(base))
        result = stage / "Spanish.3dsx"
        cmd = [sys.executable, str(stage / "fix.py"), str(result), "es"]
        if args.hd:
            cmd.append("hd")
        if args.fog_style:
            cmd.append("estilo")
        subprocess.run(cmd, cwd=stage, env=env, check=True)
        with result.open("rb") as f:
            if f.read(4) != b"3DSX":
                raise RuntimeError("Invalid output.")
        with output.open("xb") as dst, result.open("rb") as src:
            shutil.copyfileobj(src, dst)
    print("Built:", output)


if __name__ == "__main__":
    main()
