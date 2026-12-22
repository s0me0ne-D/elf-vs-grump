// The kitchen: six pranks round an iron range. The fields are explained in living.js.

export default {
  id: 'kitchen',
  title: 'the kitchen',

  spots: [
    { id: 'apples', name: 'the apple crate', at: 472, x: 472, y: 752, r: 62 },
    { id: 'sacks', name: 'the flour sacks', at: 355, x: 352, y: 700, r: 54 },
    { id: 'sink', name: 'the sink cupboard', at: 545, x: 532, y: 655, r: 64 },
    { id: 'jars', name: 'the jars', at: 800, x: 800, y: 372, r: 62 },
    { id: 'oven', name: 'the oven', at: 745, x: 761, y: 668, r: 48 },
    { id: 'logs', name: 'the firewood', at: 1078, x: 1084, y: 706, r: 50 },
    { id: 'dresser', name: 'the dresser', at: 1208, x: 1208, y: 442, r: 72 },
    { id: 'bowl', name: 'the apple bowl', at: 1460, x: 1455, y: 606, r: 46 },
  ],

  items: {
    canes: { name: 'Candy canes', found: 'Candy canes! Cocoa would love these.' },
    icing: { name: 'Icing', found: 'Icing! Somebody on the table needs a smile.' },
    robin: { name: 'A robin in a hat', found: 'A robin in a hat! It is looking for a little house.' },
    wrap: { name: 'Wrapping paper', found: 'So much wrapping paper! Enough for a whole door.' },
    whistle: { name: 'Carol whistle', found: 'A whistle that knows carols! It needs steam.' },
    crayons: { name: 'Party crayons', found: 'Crayons! That calendar is terribly empty.' },
  },

  pranks: [
    {
      id: 'kettle', item: 'whistle', at: 830, x: 836, y: 530, r: 52, name: 'the kettle', shows: true, effect: 'whistle',
      need: 'This kettle only hisses. It could learn a tune.',
      set: 'Now it knows every carol.',
      shout: 'It whistles CAROLS?!', melt: 'Tra la la... stop that.',
    },
    {
      id: 'pot', item: 'canes', at: 960, x: 950, y: 540, r: 54, name: 'the cocoa pot', shows: true, effect: 'sparkle',
      need: 'Plain cocoa. Something minty would help.',
      set: 'Candy canes in the cocoa. Perfect.',
      shout: 'My cocoa is MINTY?!', melt: 'Hm. One more cup.',
    },
    {
      id: 'clock', item: 'robin', at: 1100, x: 1100, y: 332, r: 72, name: 'the cuckoo clock', shows: true, effect: 'cuckoo',
      need: 'The cuckoo moved out years ago. Who would like to live here?',
      set: 'The robin moves in.',
      shout: 'That is NOT my cuckoo!', melt: 'It may stay till spring.',
    },
    {
      id: 'calendar', item: 'crayons', at: 1355, x: 1354, y: 436, r: 62, name: 'the calendar', shows: true, effect: 'sparkle',
      need: '25th: NOTHING? That will not do.',
      set: '25th: PARTY! Much better.',
      shout: 'A PARTY?! In MY house?!', melt: 'I suppose I own a hat.',
    },
    {
      id: 'cookies', item: 'icing', at: 1290, x: 1282, y: 585, r: 66, name: 'the gingerbread men', shows: true, effect: 'giggle',
      need: 'Such sad gingerbread men. If only I had icing...',
      set: 'Now every one of them smiles.',
      shout: 'WHY are they SMILING?!', melt: 'Well. They taste happier.',
    },
    {
      id: 'pantry', item: 'wrap', at: 300, x: 310, y: 470, r: 92, name: 'the pantry door', shows: true, effect: 'sparkle',
      need: 'Such a big plain door. It could be a present!',
      set: 'The biggest present in the house.',
      shout: 'WHO wrapped my PANTRY?!', melt: 'Nobody ever gave me a room.',
    },
  ],

  hides: [
    { id: 'barrel', name: 'the barrel', at: 200, x: 182, y: 640, r: 74, hx: 222, hy: 778, sound: 'rustle' },
    { id: 'table', name: 'the table', at: 1168, x: 1320, y: 730, r: 92, hx: 1192, hy: 770, sound: 'rustle' },
  ],

  round: [
    { go: 311, does: 'warm', time: 4.5, prank: 'pantry', icon: 'pantry' },
    { go: 800, does: 'warm', time: 5, prank: 'kettle', icon: 'kettle' },
    { go: 985, does: 'stir', time: 9, prank: 'pot', icon: 'pot' },
    { go: 1100, does: 'warm', time: 4, prank: 'clock', icon: 'clock' },
    { go: 1355, does: 'warm', time: 4, prank: 'calendar', icon: 'calendar' },
    { go: 1270, does: 'sip', time: 7, prank: 'cookies', icon: 'cookies' },
  ],

  crops: {
    kettle: [762, 458, 130], pot: [882, 476, 130], clock: [1034, 250, 136], calendar: [1284, 362, 140], cookies: [1180, 520, 118], pantry: [212, 330, 200],
  },

  fire: { x: 818, y: 588, w: 80, h: 92, clip: [823, 626, 71, 48], bars: [829, 840, 852, 864, 876, 888], glow: [858, 668, 130], sparks: [858, 640] },
  steam: [{ x: 948, y: 500, size: 34 }, { x: 764, y: 508, size: 20, with: 'kettle' }],
  panes: [[474, 336, 62, 50], [546, 336, 60, 50], [474, 392, 62, 98], [546, 392, 60, 98]],
};
