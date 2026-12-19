#!/usr/bin/env python3
"""Benennt die langen C++-Abschnittsnamen (.text._ZN...) in einer .fap kuerzer um.

Das spart ca. 20 KB RAM auf dem Flipper (siehe README, Abschnitt "Building").
Ersatz fuer die Rename-Funktion aus build-and-clear.py, aber ohne lief und ohne
Upload - damit es in GitHub Actions laeuft.

Aufruf: python3 scripts/clear-sections.py dist/chief_cooker.fap
"""
import glob
import pathlib
import subprocess
import sys

fap = sys.argv[1] if len(sys.argv) > 1 else "dist/chief_cooker.fap"
objcopy_override = sys.argv[2] if len(sys.argv) > 2 else None


def find_tool(name):
    if objcopy_override and name == "objcopy":
        return objcopy_override
    home = pathlib.Path.home() / ".ufbt" / "toolchain"
    hits = sorted(glob.glob(str(home / "**" / f"arm-none-eabi-{name}"), recursive=True))
    if not hits:
        sys.exit(f"arm-none-eabi-{name} nicht unter {home} gefunden")
    return hits[0]


objcopy = find_tool("objcopy")
objdump = objcopy_override.replace("objcopy", "objdump") if objcopy_override else find_tool("objdump")

# Abschnittsnamen aus "objdump -h" lesen (Zeilen: Idx Name Size ...)
out = subprocess.run([objdump, "-h", fap], capture_output=True, text=True, check=True).stdout
names = []
lines = out.splitlines()
for line in lines:
    parts = line.split()
    if len(parts) >= 7 and parts[0].isdigit() and "_Z" in parts[1]:
        names.append(parts[1])

print(f"{len(names)} Abschnitte mit langen Namen gefunden")

CHUNK = 40
n = 0
for i in range(0, len(names), CHUNK):
    cmd = [objcopy, fap]
    for name in names[i : i + CHUNK]:
        cmd += ["--rename-section", f"{name}=_s{n}"]
        n += 1
    subprocess.run(cmd, check=True)

print(f"{n} Abschnitte umbenannt in {fap}")
