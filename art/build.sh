#!/bin/sh
# Renders every picture of the game again and writes them to assets/. Takes about an hour on four CPU cores.
# Before the first run: pip install bpy==5.3.1 scikit-image scipy pillow && python art/source/fetch_assets.py
set -e
cd "$(dirname "$0")/source"
work=${1:-/tmp/elf-vs-grump}
mkdir -p "$work/sprites" "$work/plates" "$work/fire"
for job in elf elf_joy elf_shock grump grump_angry grump_shock grump_happy grump_doze; do python sprite.py $job "$work/sprites"; done
python items.py "$work/plates"
python plates.py "$work/plates" dark mask lit happy
python firesheet.py "$work/fire"
python pack.py "$work/sprites" "$work/plates" "$work/fire" ../../assets
