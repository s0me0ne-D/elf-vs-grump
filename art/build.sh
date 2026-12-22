#!/bin/sh
# Renders every picture of the game again and writes them to assets/. Takes about three hours on four CPU cores.
# Before the first run: pip install bpy==5.3.1 scikit-image scipy pillow fonttools brotli && python art/source/fetch_assets.py
set -e
cd "$(dirname "$0")/source"
work=${1:-/tmp/elf-vs-grump}
mkdir -p "$work/sprites" "$work/fire" "$work/outside"
# some of the signs are lettered with the fonts of the game
for font in underdog:underdog-latin-400-normal balsamiq:balsamiq-sans-latin-700-normal; do
  python -c "import sys; from fontTools.ttLib import TTFont; f = TTFont(sys.argv[1]); f.flavor = None; f.save(sys.argv[2])" ../../assets/fonts/${font#*:}.woff2 ${font%%:*}.ttf
done
for job in elf elf_joy elf_shock grump grump_angry grump_shock grump_happy grump_doze grump_kitchen elf_stairs grump_stairs grump_nap; do python sprite.py $job "$work/sprites"; done
python portrait.py
python plates.py living "$work/living" dark mask lit happy
python plates.py hall "$work/hall" dark mask lit
python plates.py kitchen "$work/kitchen" dark mask lit happy
python plates.py landing "$work/landing" dark mask lit
python plates.py bedroom "$work/bedroom" dark mask lit happy
python items.py "$work/living"
python items_kitchen.py "$work/kitchen"
python items_bedroom.py "$work/bedroom"
python exterior.py "$work/outside"
python firesheet.py "$work/fire"
python pack.py "$work" ../../assets
