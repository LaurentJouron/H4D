// ── CONSTANTES (mêmes valeurs que le code Kivy) ──────────────────────────────
const V_NB_LINES      = 8;
const V_LINES_SPACING = 0.4;
const H_NB_LINES      = 8;
const H_LINES_SPACING = 0.15;
const SPEED           = 0.8;
const SPEED_X         = 3.5;
const NB_TILES        = 16;
const SHIP_WIDTH      = 0.1;
const SHIP_HEIGHT     = 0.035;
const SHIP_BASE_Y     = 0.04;

// ── ÉTAT ─────────────────────────────────────────────────────────────────────
const canvas  = document.getElementById('c');
const ctx     = canvas.getContext('2d');
const scoreEl = document.getElementById('score');
const menuEl  = document.getElementById('menu');
const titleEl = document.getElementById('menu-title');
const btnEl   = document.getElementById('menu-btn');

let W, H, perspX, perspY;
let offsetY = 0, offsetX = 0, currentY = 0, speedX = 0;
let tiles   = [];
let started = false;
let animId  = null;
let lastTs  = 0;

// ── RESIZE ───────────────────────────────────────────────────────────────────
function resize() {
  W = canvas.width  = canvas.offsetWidth;
  H = canvas.height = canvas.offsetHeight;
  perspX = W / 2;
  perspY = H * 0.75;
}

// ── TRANSFORM PERSPECTIVE ────────────────────────────────────────────────────
// Coordonnées en entrée : x en pixels, y en pixels (0=haut, H=bas)
// Le point de fuite est à (perspX, perspY) depuis le haut
// Le vaisseau est en bas → y proche de H
// La piste défile de bas en haut
function tr(x, y) {
  // On mappe y : 0 (haut écran) → perspY, H (bas écran) → 0
  // pour avoir la même convention que Kivy (y=0 en bas)
  const ky   = H - y;                                   // y Kivy-style
  const linY = Math.min(ky * perspY / H, perspY);
  const dX   = x - perspX;
  const dY   = perspY - linY;
  let   fy   = dY / perspY;
  fy = Math.pow(fy, 4);
  return [
    perspX + dX * fy,
    H - (perspY - fy * perspY)   // retour en coords Canvas
  ];
}

// ── GRILLE ───────────────────────────────────────────────────────────────────
// lineX : position pixel d'une colonne logique
function lineX(idx) {
  return perspX + (idx - 0.5) * V_LINES_SPACING * W + offsetX;
}

// lineY : position pixel d'une rangée relative (0 = au pied du vaisseau = bas)
function lineY(row) {
  // row=0 doit être en bas (y=H), row croissant monte vers le haut
  // On utilise offsetY pour le scroll : quand offsetY augmente la piste avance
  return H - (row * H_LINES_SPACING * H - offsetY);
}

// Coordonnées pixel du coin inférieur gauche d'une tuile logique (tx, ty)
function tileXY(tx, ty) {
  return [lineX(tx), lineY(ty - currentY)];
}

// ── TUILES ───────────────────────────────────────────────────────────────────
function preFill() {
  for (let i = 0; i < 10; i++) tiles.push([0, i]);
}

function generateTiles() {
  tiles = tiles.filter(t => t[1] >= currentY);

  let lx = tiles.length ? tiles[tiles.length-1][0] : 0;
  let ly = tiles.length ? tiles[tiles.length-1][1] + 1 : 0;

  const s = -Math.floor(V_NB_LINES / 2) + 1;
  const e = s + V_NB_LINES - 1;

  while (tiles.length < NB_TILES) {
    let r = Math.floor(Math.random() * 3);
    if (lx <= s) r = 1;
    if (lx >= e) r = 2;

    tiles.push([lx, ly]);
    if (r === 1) { lx++; tiles.push([lx, ly]); ly++; tiles.push([lx, ly]); }
    else if (r === 2) { lx--; tiles.push([lx, ly]); ly++; tiles.push([lx, ly]); }
    ly++;
  }
}

// ── COLLISION ─────────────────────────────────────────────────────────────────
// Le vaisseau est centré en X pixel = W/2.
// On cherche son index de colonne logique (shipCol) :
//   lineX(col) = perspX + (col - 0.5) * spacing + offsetX
//   => col = (W/2 - perspX - offsetX) / spacing + 0.5
// On vérifie qu'il existe une tuile (tx, currentY) avec tx <= shipCol <= tx+1
function isOnTrack() {
  const spacing = V_LINES_SPACING * W;
  const col = (W / 2 - perspX - offsetX) / spacing + 0.5;
  for (const [tx, ty] of tiles) {
    if (ty === currentY && col >= tx && col <= tx + 1) return true;
  }
  return false;
}

// ── DESSIN ───────────────────────────────────────────────────────────────────
function draw() {
  ctx.clearRect(0, 0, W, H);

  // Tuiles blanches
  ctx.fillStyle = 'rgba(255,255,255,0.92)';
  const n = Math.min(tiles.length, NB_TILES);
  for (let i = 0; i < n; i++) {
    const [tx, ty] = tiles[i];
    const [x0, y0] = tileXY(tx,     ty);
    const [x1, y1] = tileXY(tx + 1, ty + 1);

    const [ax, ay] = tr(x0, y0);
    const [bx, by] = tr(x0, y1);
    const [cx2,cy2]= tr(x1, y1);
    const [dx, dy] = tr(x1, y0);

    ctx.beginPath();
    ctx.moveTo(ax,ay); ctx.lineTo(bx,by); ctx.lineTo(cx2,cy2); ctx.lineTo(dx,dy);
    ctx.closePath(); ctx.fill();
  }

  // Grille
  ctx.strokeStyle = 'rgba(0,200,255,0.45)';
  ctx.lineWidth   = 1;
  const si = -Math.floor(V_NB_LINES / 2) + 1;
  for (let i = si; i < si + V_NB_LINES; i++) {
    const lx = lineX(i);
    const [ax,ay] = tr(lx, 0);
    const [bx,by] = tr(lx, H);
    ctx.beginPath(); ctx.moveTo(ax,ay); ctx.lineTo(bx,by); ctx.stroke();
  }
  const xL = lineX(si), xR = lineX(si + V_NB_LINES - 1);
  for (let i = 0; i < H_NB_LINES; i++) {
    const ly = lineY(i);
    const [ax,ay] = tr(xL, ly);
    const [bx,by] = tr(xR, ly);
    ctx.beginPath(); ctx.moveTo(ax,ay); ctx.lineTo(bx,by); ctx.stroke();
  }

  // Vaisseau (bas de l'écran, centré)
  const cx  = W / 2;
  const by2 = H - SHIP_BASE_Y * H;
  const hw  = SHIP_WIDTH * W / 2;
  const sh  = SHIP_HEIGHT * H;
  const [p1x,p1y] = tr(cx - hw, by2);
  const [p2x,p2y] = tr(cx,      by2 - sh);
  const [p3x,p3y] = tr(cx + hw, by2);
  ctx.beginPath();
  ctx.moveTo(p1x,p1y); ctx.lineTo(p2x,p2y); ctx.lineTo(p3x,p3y);
  ctx.closePath();
  ctx.fillStyle   = '#00e5ff';
  ctx.shadowColor = '#00e5ff';
  ctx.shadowBlur  = 18;
  ctx.fill();
  ctx.shadowBlur  = 0;
}

// ── BOUCLE PRINCIPALE ────────────────────────────────────────────────────────
function loop(ts) {
  const dt = Math.min((ts - lastTs) / 1000, 0.05);
  lastTs = ts;

  if (started) {
    // Scroll vertical
    offsetY += SPEED * H / 100 * dt * 60;
    const sy = H_LINES_SPACING * H;
    while (offsetY >= sy) {
      offsetY  -= sy;
      currentY += 1;
      scoreEl.textContent = 'SCORE: ' + currentY;
      generateTiles();
    }

    // Déplacement latéral
    offsetX += speedX * W / 100 * dt * 60;

    // Game over si hors piste
    if (!isOnTrack()) {
      started = false;
      titleEl.textContent = 'GAME OVER';
      btnEl.textContent   = 'RESTART';
      menuEl.classList.remove('hidden');
    }
  }

  draw();
  animId = requestAnimationFrame(loop);
}

// ── RESET & START ────────────────────────────────────────────────────────────
function reset() {
  offsetY = offsetX = currentY = speedX = 0;
  tiles = [];
  scoreEl.textContent = 'SCORE: 0';
  preFill();
  generateTiles();
}

function startGame() {
  reset();
  started = true;
  menuEl.classList.add('hidden');
}

// ── CONTRÔLES ────────────────────────────────────────────────────────────────
window.addEventListener('keydown', e => {
  if (!started) return;
  if (e.key === 'ArrowLeft')  speedX =  SPEED_X;
  if (e.key === 'ArrowRight') speedX = -SPEED_X;
});
window.addEventListener('keyup', e => {
  if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') speedX = 0;
});
canvas.addEventListener('touchstart', e => {
  if (!started) return;
  speedX = e.touches[0].clientX < W / 2 ? SPEED_X : -SPEED_X;
}, { passive: true });
canvas.addEventListener('touchend', () => speedX = 0, { passive: true });
btnEl.addEventListener('click', startGame);

// ── INIT ─────────────────────────────────────────────────────────────────────
window.addEventListener('resize', resize);
window.addEventListener('load', () => {
  resize();
  reset();
  lastTs = performance.now();
  loop(lastTs);
});