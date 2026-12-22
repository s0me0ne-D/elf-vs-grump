// The bedroom under the roof: eight pranks, and an owl asleep on the wardrobe. The fields are explained in living.js.

export default {
  id: 'bedroom',
  title: 'the bedroom',

  spots: [
    { id: 'hatboxes', name: 'the hat boxes', at: 560, x: 558, y: 312, r: 62 },
    { id: 'laundry', name: 'the laundry basket', at: 690, x: 678, y: 700, r: 58 },
    { id: 'rug', name: 'under the rug', at: 640, x: 610, y: 822, r: 48 },
    { id: 'pillows', name: 'the pillows', at: 1265, x: 1270, y: 625, r: 48 },
    { id: 'underbed', name: 'under the bed', at: 1180, x: 1170, y: 770, r: 48 },
    { id: 'drawer', name: 'the nightstand', at: 1405, x: 1410, y: 672, r: 46 },
    { id: 'suitcase', name: 'the suitcase', at: 1440, x: 1434, y: 764, r: 48 },
  ],

  items: {
    jumper: { name: 'Christmas jumper', found: 'A Christmas jumper, size XXL! The wardrobe is waiting.' },
    flakes: { name: 'Paper snowflakes', found: 'Paper snowflakes! They belong on a window.' },
    key: { name: 'Little key', found: 'A little key. What could it open?' },
    teddy: { name: 'Teddy bear', found: 'A teddy bear! Nobody should sleep alone.' },
    brush: { name: 'Snow brush', found: 'A brush full of frost! It paints on glass.' },
    strings: { name: 'New strings', found: 'New strings! Somebody used to play.' },
    bell: { name: 'Party bell', found: 'A party bell with a bow! It beats any alarm.' },
    shoes: { name: 'Elf shoes', found: 'Elf shoes in his size! With bells on.' },
  },

  pranks: [
    {
      id: 'jumper', item: 'jumper', at: 465, x: 465, y: 510, r: 78, name: 'the wardrobe', shows: true, effect: 'sparkle',
      need: 'Twelve vests, all the same. He needs something warm and silly.',
      set: 'A reindeer jumper, right in front.',
      shout: 'Is that a REINDEER?!', melt: 'It is... very soft.',
    },
    {
      id: 'window', item: 'flakes', at: 780, x: 781, y: 372, r: 84, name: 'the window', shows: true, effect: 'sparkle',
      need: 'Such a bare window. Paper snow would suit it.',
      set: 'Snowflakes that never melt.',
      shout: 'It is snowing INSIDE?!', melt: 'No two are the same. Hm.',
    },
    {
      id: 'chest', item: 'key', at: 510, x: 510, y: 706, r: 74, name: 'the old chest', shows: true, effect: 'squeak',
      need: 'Locked. There must be a key somewhere.',
      set: 'His old toys! They missed him.',
      shout: 'My... my DUCK?!', melt: 'Hello, old friend.',
    },
    {
      id: 'mirror', item: 'brush', at: 985, x: 986, y: 350, r: 80, name: 'the mirror', shows: true, effect: 'giggle',
      need: 'It only ever sees a frown. Something could smile back.',
      set: 'HO HO! Hello, you.',
      shout: 'WHO is smiling at me?!', melt: 'Hello... me.',
    },
    {
      id: 'uke', item: 'strings', at: 1136, x: 1136, y: 366, r: 66, name: 'the ukulele', shows: true, effect: 'strum',
      need: 'No strings. No wonder the house is so quiet.',
      set: 'New strings and a bow. Tuned, too.',
      shout: 'Who TUNED it?!', melt: 'I used to know this one.',
    },
    {
      id: 'bed', item: 'teddy', at: 1130, x: 1085, y: 640, r: 82, name: 'the bed', not: 'nap', shows: true, effect: 'squeak',
      need: 'A big bed for one. It looks lonely.',
      set: 'One teddy, tucked in.',
      shout: 'There is a BEAR in my bed!', melt: 'You may keep the left side.',
    },
    {
      id: 'alarm', item: 'bell', at: 1385, x: 1390, y: 556, r: 58, name: 'the alarm clock', shows: true, effect: 'ring',
      need: 'It rings like a tax letter. It needs a jolly bell.',
      set: 'It will ring in the holidays now.',
      shout: 'Half past PARTY?!', melt: 'Better than the old one.',
    },
    {
      id: 'shoes', item: 'shoes', at: 930, x: 946, y: 782, r: 50, name: 'the slippers', shows: true, effect: 'jingle',
      need: 'Old plaid slippers. I know a shoemaker who would cry.',
      set: 'Curly toes and bells. A classic.',
      shout: 'My feet JINGLE?!', melt: 'They do fit nicely.',
    },
  ],

  hides: [
    { id: 'screen', name: 'the folding screen', at: 300, x: 228, y: 615, r: 112, hx: 336, hy: 772 },
    { id: 'bed', name: 'the bed', at: 890, x: 880, y: 640, r: 72, hx: 960, hy: 738, not: 'nap', sound: 'rustle' },
  ],

  round: [
    { go: 1380, does: 'warm', time: 3.5, prank: 'alarm', icon: 'alarm' },
    { go: 950, does: 'warm', time: 3.5, prank: 'shoes', icon: 'shoes' },
    { go: 780, does: 'warm', time: 4, prank: 'window', icon: 'window' },
    { go: 440, does: 'warm', time: 4, prank: 'jumper', icon: 'jumper' },
    { go: 540, does: 'warm', time: 3.5, prank: 'chest', icon: 'chest' },
    { go: 985, does: 'warm', time: 4, prank: 'mirror', icon: 'mirror' },
    { go: 1136, does: 'warm', time: 3.5, prank: 'uke', icon: 'uke' },
    { go: 1000, does: 'nap', time: 12, prank: 'bed', icon: 'bed' },
  ],

  crops: {
    alarm: [1332, 484, 112], shoes: [890, 730, 112], window: [702, 292, 158], jumper: [380, 420, 170], chest: [424, 624, 172], mirror: [912, 262, 148],
    uke: [1072, 300, 130], bed: [1120, 520, 190], owl: [316, 254, 112],
  },

  // Running wakes the owl, and the owl calls the grump. `x, y` is its beak, `check` is where he comes to look around.
  owl: { x: 373, y: 300, check: 900 },
  fixed: { nap: { y: 0, top: 330, x: 975, z: [1050, 350] } },
  panes: [[704, 262, 74, 86], [792, 262, 68, 86], [704, 358, 74, 100], [792, 358, 68, 100]],
};
