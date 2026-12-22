# Elf vs Grump

An original Christmas prank game for the browser: a kind elf sneaks around a grump's house and fills it with festive mischief.

**Status:** graphics sample. The game itself is not built yet.

![Room sample](art/samples/room.webp)

## How the art is made

The characters and the room are modelled in 3D by code and rendered to images with Blender's Cycles engine. The game will only load the finished images, so players' devices do no 3D work. No third-party models or textures are used.

To render the sample again (Python 3.13):

```sh
pip install bpy==5.3.1 scikit-image pillow
cd art/source
python portrait.py                       # the painting on the wall, used by room.py
python room.py 1920 1080 44 1 final.png   # width, height, samples, fur density, output
python post.py final.png room.png         # fire colour, glow, vignette
```

`lib.py` holds the modelling helpers, `chars.py` the elf and the grump, `extras.py` the wallpaper and stonework, `room.py` the room, props and lighting.
