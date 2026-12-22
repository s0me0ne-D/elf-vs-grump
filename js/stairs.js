// The way between the two floors: up the stairs in the hall, then out through the arch of the landing.
// `u` runs from 0 (standing in the hall) to 1 (standing on the landing). The numbers are places in the 3D rooms:
// share of the way, depth into the room, height.
const HALL = [[0, -1.1, 0], [0.16, 0.18, 0], [0.55, 2.33, 1.88]];
const LANDING = [[0.55, 3.2, -1.25], [0.74, 1.6, 0], [1, -1.1, 0]];
export const TURN = 0.55;

// The same camera as in the pictures: how far a point is, and how high it appears.
const LANE = 8.5654;
const look = (y, z) => {
  const far = 0.99934 * (y + 9.6) - 0.03643 * (z - 1.95), up = 0.03643 * (y + 9.6) + 0.99934 * (z - 1.95);
  return { y: 450 - (2044.4 * up) / far, scale: LANE / far };
};

export function onStairs(u) {
  const path = u < TURN ? HALL : LANDING, i = u < path[1][0] ? 0 : 1, [a, y0, z0] = path[i], [b, y1, z1] = path[i + 1];
  const k = Math.max(0, Math.min(1, (u - a) / (b - a))), y = y0 + (y1 - y0) * k;
  const fade = Math.min(1, Math.abs(u - TURN) / 0.09);
  return { room: u < TURN ? 'hall' : 'landing', ...look(y, z0 + (z1 - z0) * k), alpha: fade, behind: u >= TURN && y > 1.6 };
}

// The opening of the arch, for clipping whoever is still behind it.
export function arch(g) {
  const foot = look(1.6, 0), rise = look(1.6, 1.6), top = look(1.6, 2.28), half = 134;
  g.beginPath();
  g.moveTo(276 - half, foot.y);
  g.lineTo(276 - half, rise.y);
  g.ellipse(276, rise.y, half, rise.y - top.y, 0, Math.PI, 0);
  g.lineTo(276 + half, foot.y);
  g.closePath();
}
