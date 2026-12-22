// The living room: where things are (in 1600 x 900 stage pixels), what the elf can find, and the grump's day.

export const STAGE = { w: 1600, h: 900, floor: 841 };

// Places to search. `at` is where the elf stands, `x, y, r` the clickable circle.
export const SPOTS = [
  { id: 'crate', name: 'the crate of baubles', at: 345, x: 332, y: 812, r: 62 },
  { id: 'gifts', name: 'the presents', at: 175, x: 190, y: 770, r: 80 },
  { id: 'stockings', name: 'the stockings', at: 742, x: 742, y: 545, r: 62 },
  { id: 'basket', name: 'the log basket', at: 1165, x: 1165, y: 655, r: 55 },
  { id: 'shelf', name: 'the bookshelf', at: 1330, x: 1318, y: 345, r: 85 },
  { id: 'table', name: 'the side table', at: 1478, x: 1490, y: 655, r: 62 },
];

export const ITEMS = {
  bells: { name: 'Jingle bells', found: 'Jingle bells! These belong under someone.' },
  dust: { name: 'Stardust', found: 'Stardust! It would look lovely in a fire.' },
  paint: { name: 'Red paint', found: 'Red paint! That grumpy sign needs an edit.' },
  hat: { name: 'Santa hat', found: 'A Santa hat! Somebody in a frame could wear it.' },
};

// What hides in the two spots that hold no item.
export const EXTRAS = [
  { id: 'cookie', text: 'A cookie! Courage restored.' },
  { id: 'coal', text: 'Just a lump of coal. Classic Grump.' },
];

// Kind pranks. `item` is needed to set one up; the grump triggers it at his matching stop.
export const PRANKS = [
  {
    id: 'chair', item: 'bells', at: 1262, x: 1325, y: 640, r: 105, name: 'the armchair',
    need: 'His favourite chair. Something noisy under the cushion?',
    set: 'Bells tucked under the cushion.',
    shout: 'WHAT the jingle?!', melt: 'Hmph. Catchy, though.',
  },
  {
    id: 'fire', item: 'dust', at: 800, x: 797, y: 640, r: 92, name: 'the fireplace',
    need: 'A plain old fire. It could use some sparkle.',
    set: 'Stardust sprinkled on the logs.',
    shout: 'My fire is a DISCO?!', melt: 'Well... it is rather pretty.',
  },
  {
    id: 'portrait', item: 'hat', at: 1146, x: 1146, y: 318, r: 74, name: 'the portrait',
    need: 'So serious! This portrait needs a festive touch.',
    set: 'Much better. Very jolly.',
    shout: 'WHO put me in a HAT?!', melt: 'I do look dashing.',
  },
  {
    id: 'sign', item: 'paint', at: 1000, x: 1006, y: 318, r: 64, name: 'the sign',
    need: 'NO CAROLS? If only I had some paint...',
    set: 'Fixed your sign for you.',
    shout: 'MORE carols?! I never!', melt: 'Fine. ONE carol.',
  },
];

// Places to hide. The elf slips behind the furniture.
export const HIDES = [
  { id: 'tree', name: 'the tree', at: 330, x: 285, y: 520, r: 135, hx: 372, hy: 742 },
  { id: 'chair', name: 'the armchair', at: 1236, x: 1236, y: 560, r: 46, hx: 1262, hy: 752 },
];

// The grump's round through the room, over and over.
export const ROUND = [
  { go: 1290, does: 'doze', time: 13, prank: 'chair', icon: 'chair' },
  { go: 800, does: 'warm', time: 7, prank: 'fire', icon: 'fire' },
  { go: 1000, does: 'warm', time: 4.5, prank: 'sign', icon: 'sign' },
  { go: 1146, does: 'warm', time: 4.5, prank: 'portrait', icon: 'portrait' },
  { go: 1890, does: 'away', time: 15, icon: 'mug' },
];

// Round pictures above the grump's head, cut from the room itself: x, y, size.
export const ICON_CROPS = {
  chair: [1235, 480, 210], fire: [700, 560, 195], sign: [945, 265, 122], portrait: [1080, 250, 136],
};

export const HINTS = [
  'The grump is making cocoa in the kitchen. Search the room while he is away!',
  'Click a place to search it. Click twice to run, but running is noisy.',
  'When you hear him coming, hide behind the tree.',
  'He dozes in his chair and turns his back at the fire. Tiptoe past him then.',
];
