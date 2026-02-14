const GRID_COLS = 32;
const GRID_ROWS = 20;
const STORAGE_KEY = "snake_arena_best";

const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");

const scoreEl = document.getElementById("score");
const bestEl = document.getElementById("best");
const difficultyEl = document.getElementById("difficulty");
const startBtn = document.getElementById("startBtn");
const pauseBtn = document.getElementById("pauseBtn");
const resetBtn = document.getElementById("resetBtn");
const overlay = document.getElementById("overlay");

let bestScore = Number(localStorage.getItem(STORAGE_KEY) || 0);
bestEl.textContent = String(bestScore);

let cellSize = 20;
let snake = [];
let direction = { x: 1, y: 0 };
let queuedDirection = { x: 1, y: 0 };
let food = { x: 0, y: 0 };
let score = 0;
let running = false;
let paused = false;
let loopStarted = false;
let lastTick = 0;
let tickDelay = Number(difficultyEl.value);

function updateCanvasSize() {
  const parent = canvas.parentElement;
  const rect = parent.getBoundingClientRect();
  const maxWidth = Math.floor(rect.width - 28);
  const maxHeight = Math.floor(rect.height - 28);

  const cellByWidth = Math.floor(maxWidth / GRID_COLS);
  const cellByHeight = Math.floor(maxHeight / GRID_ROWS);
  cellSize = Math.max(14, Math.min(cellByWidth, cellByHeight));

  canvas.width = cellSize * GRID_COLS;
  canvas.height = cellSize * GRID_ROWS;

  drawBoard();
}

function resetState() {
  const cx = Math.floor(GRID_COLS / 2);
  const cy = Math.floor(GRID_ROWS / 2);

  snake = [
    { x: cx, y: cy },
    { x: cx - 1, y: cy },
    { x: cx - 2, y: cy },
  ];

  direction = { x: 1, y: 0 };
  queuedDirection = { ...direction };
  score = 0;
  scoreEl.textContent = "0";
  spawnFood();
}

function spawnFood() {
  while (true) {
    const candidate = {
      x: Math.floor(Math.random() * GRID_COLS),
      y: Math.floor(Math.random() * GRID_ROWS),
    };

    if (!snake.some((part) => part.x === candidate.x && part.y === candidate.y)) {
      food = candidate;
      return;
    }
  }
}

function setOverlay(text, visible) {
  overlay.textContent = text;
  overlay.classList.toggle("show", visible);
}

function startGame() {
  tickDelay = Number(difficultyEl.value);
  resetState();
  lastTick = 0;
  running = true;
  paused = false;
  pauseBtn.disabled = false;
  pauseBtn.textContent = "Pause";
  difficultyEl.disabled = true;
  setOverlay("", false);
  drawBoard();

  if (!loopStarted) {
    loopStarted = true;
    requestAnimationFrame(loop);
  }
}

function pauseGame() {
  if (!running) return;

  paused = !paused;
  pauseBtn.textContent = paused ? "Resume" : "Pause";
  setOverlay(paused ? "Paused" : "", paused);
}

function stopGame(text) {
  running = false;
  paused = false;
  pauseBtn.disabled = true;
  pauseBtn.textContent = "Pause";
  difficultyEl.disabled = false;
  setOverlay(text, true);
}

function saveBestIfNeeded() {
  if (score > bestScore) {
    bestScore = score;
    bestEl.textContent = String(bestScore);
    localStorage.setItem(STORAGE_KEY, String(bestScore));
  }
}

function isCollision(head) {
  if (head.x < 0 || head.y < 0 || head.x >= GRID_COLS || head.y >= GRID_ROWS) {
    return true;
  }

  return snake.some((part) => part.x === head.x && part.y === head.y);
}

function tick() {
  direction = { ...queuedDirection };
  const nextHead = {
    x: snake[0].x + direction.x,
    y: snake[0].y + direction.y,
  };

  if (isCollision(nextHead)) {
    saveBestIfNeeded();
    stopGame("Game Over");
    return;
  }

  snake.unshift(nextHead);

  if (nextHead.x === food.x && nextHead.y === food.y) {
    score += 1;
    scoreEl.textContent = String(score);
    spawnFood();
  } else {
    snake.pop();
  }

  drawBoard();
}

function drawBoard() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  for (let y = 0; y < GRID_ROWS; y += 1) {
    for (let x = 0; x < GRID_COLS; x += 1) {
      const shade = (x + y) % 2 === 0 ? "#10202d" : "#0d1a25";
      ctx.fillStyle = shade;
      ctx.fillRect(x * cellSize, y * cellSize, cellSize, cellSize);
    }
  }

  const fx = food.x * cellSize;
  const fy = food.y * cellSize;
  const r = Math.floor(cellSize * 0.42);
  const cx = fx + Math.floor(cellSize / 2);
  const cy = fy + Math.floor(cellSize / 2);

  ctx.fillStyle = "#ff6b5f";
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.fill();

  snake.forEach((part, index) => {
    const px = part.x * cellSize;
    const py = part.y * cellSize;

    ctx.fillStyle = index === 0 ? "#4df3a7" : "#2ecb87";
    roundRect(ctx, px + 1, py + 1, cellSize - 2, cellSize - 2, 6);
    ctx.fill();
  });
}

function roundRect(context, x, y, width, height, radius) {
  const r = Math.min(radius, width / 2, height / 2);
  context.beginPath();
  context.moveTo(x + r, y);
  context.arcTo(x + width, y, x + width, y + height, r);
  context.arcTo(x + width, y + height, x, y + height, r);
  context.arcTo(x, y + height, x, y, r);
  context.arcTo(x, y, x + width, y, r);
  context.closePath();
}

function setDirection(newDir) {
  if (!running || paused) return;

  if (newDir.x === -direction.x && newDir.y === -direction.y) {
    return;
  }

  queuedDirection = newDir;
}

function handleKeydown(event) {
  const key = event.key.toLowerCase();
  const map = {
    arrowup: { x: 0, y: -1 },
    w: { x: 0, y: -1 },
    arrowdown: { x: 0, y: 1 },
    s: { x: 0, y: 1 },
    arrowleft: { x: -1, y: 0 },
    a: { x: -1, y: 0 },
    arrowright: { x: 1, y: 0 },
    d: { x: 1, y: 0 },
  };

  if (key === "p") {
    pauseGame();
    return;
  }

  const dir = map[key];
  if (dir) {
    event.preventDefault();
    setDirection(dir);
  }
}

function loop(timestamp) {
  if (running && !paused) {
    if (!lastTick || timestamp - lastTick >= tickDelay) {
      lastTick = timestamp;
      tick();
    }
  }

  requestAnimationFrame(loop);
}

startBtn.addEventListener("click", startGame);
pauseBtn.addEventListener("click", pauseGame);
resetBtn.addEventListener("click", () => {
  saveBestIfNeeded();
  stopGame("Press Start");
  resetState();
  drawBoard();
});

window.addEventListener("keydown", handleKeydown);
window.addEventListener("resize", updateCanvasSize);

for (const button of document.querySelectorAll(".mobile-pad button")) {
  button.addEventListener("click", () => {
    const dir = button.dataset.dir;
    if (dir === "up") setDirection({ x: 0, y: -1 });
    if (dir === "down") setDirection({ x: 0, y: 1 });
    if (dir === "left") setDirection({ x: -1, y: 0 });
    if (dir === "right") setDirection({ x: 1, y: 0 });
  });
}

resetState();
updateCanvasSize();
stopGame("Press Start");
