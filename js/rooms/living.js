// The living room: where things are (in pixels of its 1600 x 900 picture), what is hidden, and what the grump does here.

export default {
  id: 'living',
  title: 'the living room',

  // Places to search. `at` is where the elf stands, `x, y, r` the clickable circle.
  spots: [
    { id: 'crate', name: 'the crate of baubles', at: 345, x: 332, y: 812, r: 62 },
    { id: 'gifts', name: 'the presents', at: 185, x: 200, y: 762, r: 82 },
    { id: 'stockings', name: 'the stockings', at: 742, x: 742, y: 545, r: 62 },
    { id: 'basket', name: 'the log basket', at: 1088, x: 1092, y: 712, r: 58 },
    { id: 'shelf', name: 'the bookshelf', at: 1300, x: 1300, y: 345, r: 82 },
    { id: 'table', name: 'the side table', at: 1470, x: 1484, y: 650, r: 60 },
  ],

  items: {
    bells: { name: 'Jingle bells', found: 'Jingle bells! These belong under someone.' },
    dust: { name: 'Stardust', found: 'Stardust! It would look lovely in a fire.' },
    paint: { name: 'Red paint', found: 'Red paint! That grumpy sign needs an edit.' },
    hat: { name: 'Santa hat', found: 'A Santa hat! Somebody in a frame could wear it.' },
  },

  // Kind pranks. `item` is needed to set one up; the grump triggers it at his matching stop.
  // `shows` marks pranks that change the picture as soon as they are set; `not` is what the grump must not be doing there.
  pranks: [
    {
      id: 'chair', item: 'bells', at: 1290, x: 1310, y: 655, r: 92, name: 'the armchair', not: 'doze', effect: 'jingle',
      need: 'His favourite chair. Something noisy under the cushion?',
      set: 'Bells tucked under the cushion.',
      shout: 'WHAT the jingle?!', melt: 'Hmph. Catchy, though.',
    },
    {
      id: 'fire', item: 'dust', at: 800, x: 797, y: 640, r: 92, name: 'the fireplace', effect: 'magic',
      need: 'A plain old fire. It could use some sparkle.',
      set: 'Stardust sprinkled on the logs.',
      shout: 'My fire is a DISCO?!', melt: 'Well... it is rather pretty.',
    },
    {
      id: 'portrait', item: 'hat', at: 1146, x: 1146, y: 318, r: 74, name: 'the portrait', shows: true, effect: 'sparkle',
      need: 'So serious! This portrait needs a festive touch.',
      set: 'Much better. Very jolly.',
      shout: 'WHO put me in a HAT?!', melt: 'I do look dashing.',
    },
    {
      id: 'sign', item: 'paint', at: 1000, x: 1006, y: 318, r: 64, name: 'the sign', shows: true, effect: 'sparkle',
      need: 'NO CAROLS? If only I had some paint...',
      set: 'Fixed your sign for you.',
      shout: 'MORE carols?! I never!', melt: 'Fine. ONE carol.',
    },
  ],

  // Places to hide. The elf slips behind the furniture.
  hides: [
    { id: 'tree', name: 'the tree', at: 330, x: 285, y: 520, r: 135, hx: 372, hy: 742, sound: 'rustle' },
    { id: 'chair', name: 'the armchair', at: 1236, x: 1345, y: 512, r: 62, hx: 1262, hy: 752, not: 'doze' },
  ],

  // What the grump does here before he walks on to the next room.
  round: [
    { go: 1290, does: 'doze', time: 13, prank: 'chair', icon: 'chair' },
    { go: 800, does: 'warm', time: 7, prank: 'fire', icon: 'fire' },
    { go: 1000, does: 'warm', time: 4.5, prank: 'sign', icon: 'sign' },
    { go: 1146, does: 'warm', time: 4.5, prank: 'portrait', icon: 'portrait' },
  ],

  // Round pictures above the grump's head, cut from the room itself: x, y, size.
  crops: { chair: [1200, 466, 250], fire: [700, 560, 195], sign: [945, 265, 122], portrait: [1080, 250, 136] },

  // Moving parts of the picture. Asleep in the chair he is drawn in place: `top` and `x` are where his head is, `z` where the snores rise.
  fixed: { doze: { y: 14, top: 352, x: 1330, z: [1408, 400] } },
  fire: { x: 701, y: 515, w: 194, h: 212, glow: [797, 705, 250], sparks: [797, 640] },
  panes: [[408, 290, 75, 87], [492, 290, 63, 87], [402, 388, 80, 108], [492, 388, 64, 108]],
};
