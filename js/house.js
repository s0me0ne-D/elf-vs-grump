// Puts the rooms together into one house. From here on every x and y is measured in the whole house, not in a room.
import living from './rooms/living.js';
import hall from './rooms/hall.js';
import kitchen from './rooms/kitchen.js';
import bedroom from './rooms/bedroom.js';
import landing from './rooms/landing.js';

export const ROOM = { w: 1600, h: 900, floor: 841 };
export const STOREY = ROOM.h + 44; // from one floor to the next

const place = (room, x, floor) => {
  const y = -floor * STOREY, shift = (o) => ({ ...o, room: room.id, floor, at: o.at + x, x: o.x + x, y: o.y + y });
  return {
    ...room, x, y, floor, w: room.w || ROOM.w, h: ROOM.h,
    spots: room.spots.map(shift),
    pranks: room.pranks.map(shift),
    hides: room.hides.map((h) => ({ ...shift(h), hx: h.hx + x, hy: h.hy + y })),
    stairs: room.stairs && shift({ ...room.stairs, id: 'stairs' }),
    round: room.round.map((s) => ({ ...s, room: room.id, floor, go: s.go + x })),
  };
};
// In the order of the grump's round.
export const ROOMS = [place(living, 0, 0), place(hall, 1600, 0), place(kitchen, 2152, 0), place(bedroom, 0, 1), place(landing, 1600, 1)];

export const HOUSE = { x: 0, y: -STOREY, w: 3752, h: ROOM.h + STOREY };
// Each storey, and where its roof begins and ends.
export const FLOORS = [{ x: 0, y: 0, w: 3752, roof: [2100, 3842] }, { x: 0, y: -STOREY, w: 2152, roof: [-90, 2242] }];
export const WALK = [[70, 3682], [70, 2082]]; // how far one can walk on each floor
export const SPOTS = ROOMS.flatMap((r) => r.spots);
export const PRANKS = ROOMS.flatMap((r) => r.pranks);
export const HIDES = ROOMS.flatMap((r) => r.hides);
export const STAIRS = ROOMS.filter((r) => r.stairs).map((r) => r.stairs);
export const ROUND = ROOMS.flatMap((r) => r.round);
export const ITEMS = Object.assign({}, ...ROOMS.map((r) => r.items));

export const roomAt = (x, floor = 0) => ROOMS.find((r) => r.floor === floor && x < r.x + r.w) || ROOMS.findLast((r) => r.floor === floor);

export const START = { elf: 480, stop: ROUND.findIndex((s) => s.prank === 'pot'), wait: 14 };
export const STAR_TIME = 600;

// What hides in the places that hold no item, in turn.
export const EXTRAS = [
  { id: 'cookie', text: 'A cookie! Courage restored.' },
  { id: 'coal', text: 'Just a lump of coal. Classic Grump.' },
];

export const HINTS = [
  'Things for your pranks are hidden all over the house. Click whatever looks worth a search.',
  'Found something? Work out where it belongs, and click there. Stuck? Try the Hint button.',
  'The grump is in the kitchen now. If he walks in on you, hide behind the tree or the furniture.',
  'The whole house is open. When he comes to one room, slip into another.',
  'The stairs in the hall lead to his bedroom. An owl sleeps there, so do not run!',
  'Click twice to run. Turn the mouse wheel to see more of the house, or less.',
];
