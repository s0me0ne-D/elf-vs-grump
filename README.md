# Elf vs Grump

An original Christmas prank game for the browser: a kind elf sneaks around a grump's house and fills it with festive mischief.

**Status:** graphics sample. The game itself is not built yet.

![Room sample](art/samples/room.webp)

## How the art is made

The characters and the room are built in 3D by code and rendered to images with Blender's Cycles engine. The game will only load the finished images, so players' devices do no 3D work.

- **Made for this project:** both characters, their clothes and fur, the tree, the presents, the rug, the fireplace, the window, the signs and the lights.
- **Scanned props and surfaces:** the armchair, clock, lamp, table, books, dishes, picture frame and similar props, plus the wood, stone, brick and cloth textures, come from [Poly Haven](https://polyhaven.com). They are [CC0](https://polyhaven.com/license), so they are free to use in any project. `art/source/assets.tsv` lists every file.

To render the sample again (Python 3.13):

```sh
pip install bpy==5.3.1 scikit-image scipy pillow
cd art/source
python fetch_assets.py                      # Poly Haven files, about 280 MB
python room.py 2560 1440 28 1 final.png     # width, height, samples, fur density, output
python fire.py fire.png                     # fluid simulation of the flames
python post.py final.png fire.png room.png  # adds the fire, glow and vignette
```

| File | What it holds |
| --- | --- |
| `lib.py`, `detail.py` | modelling helpers: sculpting, scanned materials, fur, knitting, hewn wood |
| `chars.py` | the elf and the grump |
| `extras.py` | wallpaper and stonework |
| `room.py` | the room, fireplace, window and lighting |
| `decor.py` | the tree, rug, furniture and small props |
| `fire.py`, `post.py` | the simulated fire and the finishing pass |
| `character.py` | renders one character alone, for close-up checks |
