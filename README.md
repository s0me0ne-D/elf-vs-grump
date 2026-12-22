# Elf vs Grump

An original Christmas prank game for the browser: a kind elf sneaks around a grump's house and fills it with festive mischief.

**Status:** the whole house is playable: the living room, the hall and the kitchen, and up the stairs the landing and the bedroom. Everything is open from the start.

![The whole house with the elf upstairs and the grump in the kitchen](art/samples/house.webp)

## How to play

Search the house for eighteen things, set up eighteen kind pranks, and stay out of sight while the grump walks his round. Every prank he finds lights a part of the house. All rooms are open: while he is in one, slip into another. An owl sleeps in the bedroom; if you run there, it wakes up and calls him.

| | Mouse | Keyboard |
| --- | --- | --- |
| Walk | click the floor | left and right arrows or A, D |
| Run (noisy) | click twice | hold Shift |
| Search, prank | click the thing | E near it |
| Hide | click the tree, the armchair, the barrel, the table, the folding screen or the bed | H |
| Change floors | click the stairs | up and down arrows |
| See more or less of the house | wheel | + and − |
| Hint, sound, pause | buttons | Q, M, P |

The bubble above the grump shows where he goes next, and its red rim shows how long he stays. When he is out of view, his face waits at the edge of the picture on his side. He sees what is in front of him, hears running, and notices little while he dozes or has his back turned.

## Run and host it

The game is plain HTML, CSS and JavaScript with no build step and no server code.

```sh
npm start        # serves the folder at http://localhost:8080
npm test         # checks the rules with Node 22 or newer
```

To host it for free on GitHub Pages: **Settings → Pages → Deploy from a branch → `main`, `/ (root)`**. On Vercel, import the repository and choose the preset **Other** with no build command.

| Folder | What it holds |
| --- | --- |
| `js/rooms/` | one file per room, as data: places, items, pranks, the grump's stops, texts |
| `js/house.js`, `js/stairs.js` | put the rooms together into one house, and the way between the floors |
| `js/game.js` | the rules, with no drawing in it |
| `js/art.js`, `js/main.js` | loading, drawing, input and screens |
| `js/audio.js` | all sound, synthesised in the browser |
| `assets/` | finished pictures and fonts |
| `art/` | the 3D sources the pictures are rendered from; the game never loads them |

## How the art is made

The characters and the rooms are built in 3D by code and rendered to images with Blender's Cycles engine. The game only shows the finished images, so players' devices do no 3D work.

- **Made for this project:** both characters, their clothes, fur and movements, the tree, the presents, the rugs, the fireplace, the stove, the stairs, the owl, the patchwork quilt, the windows, the signs, the lights, the snowy roof and the items.
- **Scanned props and surfaces:** the armchair, clock, lamp, table, books, dishes, picture frame and similar props, plus the wood, stone, brick and cloth textures, come from [Poly Haven](https://polyhaven.com). They are [CC0](https://polyhaven.com/license), so they are free to use in any project. `art/source/assets.tsv` lists every file.
- **Fonts:** Underdog and Balsamiq Sans, under the SIL Open Font License (`assets/fonts/LICENSE.txt`).
- **Music:** the bell figure of "Shchedryk" by Mykola Leontovych (1916), played by a synthesised music box.

To render everything again (Python 3.13):

```sh
pip install bpy==5.3.1 scikit-image scipy pillow fonttools brotli
python art/source/fetch_assets.py    # Poly Haven files, about 600 MB
sh art/build.sh                      # about three hours on four CPU cores
```

| File in `art/source` | What it holds |
| --- | --- |
| `lib.py`, `detail.py`, `extras.py` | modelling helpers: sculpting, scanned materials, fur, knitting, hewn wood |
| `chars.py` | the elf and the grump, with their moods |
| `rig.py`, `moves.py` | bones for both characters and every movement |
| `room.py`, `decor.py` | the living room, its lighting, furniture and small props |
| `kit.py`, `hall.py`, `kitchen.py`, `landing.py`, `bedroom.py` | building blocks shared by the other rooms, and those rooms |
| `portrait.py` | the two paintings of the grump that hang in the living room |
| `exterior.py` | the snowy roof edge and the snow below the house |
| `sprite.py`, `plates.py`, `items.py`, `items_kitchen.py`, `items_bedroom.py`, `firesheet.py` | render characters, room pictures, item icons and the fire |
| `pack.py` | turns the renders into the files in `assets/` |
| `fire.py`, `post.py` | the fluid simulation of the fire, and the finishing pass of the still sample |
