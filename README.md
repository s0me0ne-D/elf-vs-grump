# Elf vs Grump

An original Christmas prank game for the browser: a kind elf sneaks around a grump's house and fills it with festive mischief.

**Status:** the first room is playable. More rooms come next.

![The living room](art/samples/room.webp)

## How to play

Search the room for four things, set up four kind pranks, and stay out of sight while the grump walks his round. Every prank he finds lights a quarter of the room.

| | Mouse or touch | Keyboard |
| --- | --- | --- |
| Walk | click the floor | arrow keys or A, D |
| Run (noisy) | click twice | hold Shift |
| Search, prank | click the thing | E near it |
| Hide | click the tree or the armchair | H |
| Hint, sound, pause | buttons | Q, M, P |

The bubble above the grump shows where he goes next, and its red rim shows how long he stays. He sees what is in front of him, hears running, and notices little while he dozes or has his back turned.

## Run and host it

The game is plain HTML, CSS and JavaScript with no build step and no server code.

```sh
npm start        # serves the folder at http://localhost:8080
npm test         # checks the rules with Node 22 or newer
```

To host it for free on GitHub Pages: **Settings → Pages → Deploy from a branch → `main`, `/ (root)`**. On Vercel, import the repository and choose the preset **Other** with no build command.

| Folder | What it holds |
| --- | --- |
| `js/level.js` | the room as data: places, items, pranks, the grump's round, texts |
| `js/game.js` | the rules, with no drawing in it |
| `js/art.js`, `js/main.js` | loading, drawing, input and screens |
| `js/audio.js` | all sound, synthesised in the browser |
| `assets/` | finished pictures and fonts |
| `art/` | the 3D sources the pictures are rendered from; the game never loads them |

## How the art is made

The characters and the room are built in 3D by code and rendered to images with Blender's Cycles engine. The game only shows the finished images, so players' devices do no 3D work.

- **Made for this project:** both characters, their clothes, fur and movements, the tree, the presents, the rug, the fireplace, the window, the signs, the lights and the items.
- **Scanned props and surfaces:** the armchair, clock, lamp, table, books, dishes, picture frame and similar props, plus the wood, stone, brick and cloth textures, come from [Poly Haven](https://polyhaven.com). They are [CC0](https://polyhaven.com/license), so they are free to use in any project. `art/source/assets.tsv` lists every file.
- **Fonts:** Underdog and Balsamiq Sans, under the SIL Open Font License (`assets/fonts/LICENSE.txt`).
- **Music:** the bell figure of "Shchedryk" by Mykola Leontovych (1916), played by a synthesised music box.

To render everything again (Python 3.13):

```sh
pip install bpy==5.3.1 scikit-image scipy pillow
python art/source/fetch_assets.py    # Poly Haven files, about 280 MB
sh art/build.sh                      # about an hour on four CPU cores
```

| File in `art/source` | What it holds |
| --- | --- |
| `lib.py`, `detail.py`, `extras.py` | modelling helpers: sculpting, scanned materials, fur, knitting, hewn wood |
| `chars.py` | the elf and the grump, with their moods |
| `rig.py`, `moves.py` | bones for both characters and every movement |
| `room.py`, `decor.py` | the room, its lighting, furniture and small props |
| `sprite.py`, `plates.py`, `items.py`, `firesheet.py` | render characters, room pictures, item icons and the fire |
| `pack.py` | turns the renders into the files in `assets/` |
| `fire.py`, `post.py` | the fluid simulation of the fire, and the finishing pass of the still sample |
