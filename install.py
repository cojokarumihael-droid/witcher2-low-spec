"""Apply the graphics profile to an existing Steam Proton prefix."""
import argparse
import configparser
import os
from pathlib import Path
import shutil
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("steamapps", type=Path, help="steamapps directory containing the game prefix")
args = parser.parse_args()
target = (args.steamapps / "compatdata/20920/pfx/drive_c/users/steamuser/Documents"
          / "Witcher 2/Config/User.ini")
if not target.is_file():
    parser.error(f"Cannot find {target}. Start the game with Proton once, then close it.")

# Preserve unrelated lines, including repeated key bindings and comments.
preset = configparser.ConfigParser(interpolation=None)
preset.optionxform = str
with Path(__file__).with_name("low.ini").open() as source:
    preset.read_file(source)
pending = {section: dict(preset[section]) for section in preset.sections()}
raw = target.read_bytes()
newline = "\r\n" if b"\r\n" in raw else "\n"
lines = []
section = None

def flush():
    for key, value in pending.pop(section, {}).items():
        lines.append(f"{key}={value}")

for line in raw.decode("utf-8-sig").splitlines():
    stripped = line.strip()
    if stripped.startswith("[") and stripped.endswith("]"):
        flush()
        section = stripped[1:-1]
    key, separator, _ = line.partition("=")
    key = key.strip()
    if separator and section in preset and key in preset[section]:
        line = f"{key}={preset[section][key]}"
        pending.get(section, {}).pop(key, None)
    lines.append(line)
flush()
for section in list(pending):
    lines.append(f"[{section}]")
    flush()
encoding = "utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"
result = (newline.join(lines) + newline).encode(encoding)
if result != raw:
    backup = target.with_name("User.ini.before-low-spec")
    if not backup.exists():
        shutil.copy2(target, backup)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as out:
        out.write(result)
    try:
        shutil.copymode(target, out.name)
        os.replace(out.name, target)
    finally:
        Path(out.name).unlink(missing_ok=True)
print("Graphics profile ready:", target)
