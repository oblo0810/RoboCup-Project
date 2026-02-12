const cells = document.querySelectorAll(".cell");
const gameOverOverlay = document.getElementById("game-over");
const gameOverTitle = document.getElementById("game-over-title");
const playAgainBtn = document.getElementById("play-again");

let startingPlayer = 1; // triangle starts
let currentPlayer = 1;

function enterFullscreen() {
  if (!document.fullscreenElement) {
    document.documentElement.requestFullscreen().catch(() => {});
  }
}

// Enter fullscreen on first user interaction (required by browsers)
document.addEventListener("touchstart", enterFullscreen, { once: true });
document.addEventListener("click", enterFullscreen, { once: true });

document.addEventListener("fullscreenchange", () => {
  const wrapper = document.getElementById("rotatable");

  if (document.fullscreenElement) {
    wrapper.classList.add("fullscreen");
  } else {
    wrapper.classList.remove("fullscreen");
  }
});


const board = document.getElementById("board");
const boardState = [[0,0,0],[0,0,0],[0,0,0]]
let gameOver = false;
let winner = 0;

cells.forEach((cell, index) => {
  cell.className = "cell";
  cell.dataset.filled = "false";
  document.addEventListener("pointerdown", handleGlobalInput);
})

function handleGlobalInput(event) {
  if (gameOver) return;

  let x, y;

  // Detect touch vs mouse
  if (event.touches && event.touches.length > 0) {
    x = event.touches[0].clientX;
    y = event.touches[0].clientY;
  } else {
    x = event.clientX;
    y = event.clientY;
  }

  // const x = event.clientX;
  // const y = event.clientY;

  const width = window.innerWidth;
  const height = window.innerHeight;

  if (document.fullscreenElement) {
    x = width - x;
    y = height - y;
  }

  const col = Math.floor((x / width) * 3);
  const row = Math.floor((y / height) * 3);

  placeMove(row, col);
}

function placeMove(row, col) {
  if (boardState[row][col] !== 0 || gameOver) return;

  const index = row * 3 + col;
  const cell = cells[index];

  if (currentPlayer === -1) {
    cell.appendChild(createCircle());
    boardState[row][col] = -1;
    currentPlayer = 1;
  } else {
    cell.appendChild(createTriangle());
    boardState[row][col] = 1;
    currentPlayer = -1;
  }

  cell.dataset.filled = "true";
  console.table(boardState);
  checkGameState();
}

// cells.forEach((cell, index) => {
//   cell.className = "cell";
//   cell.dataset.filled = "false";
//   cell.addEventListener("click", () => {
//     if (cell.dataset.filled === "true" || gameOver) {
//       return;
//     }
//     const row = Math.floor(index / 3)
//     const col = index % 3

//     if (currentPlayer === -1) {
//       cell.appendChild(createCircle());
//       boardState[row][col] = -1;
//       currentPlayer = 1;
//     } else if (currentPlayer === 1) {
//       cell.appendChild(createTriangle());
//       boardState[row][col] = 1;
//       currentPlayer = -1;
//     }
//     cell.dataset.filled = "true";
//     console.table(boardState);
//     checkGameState();
//   });
//   board.appendChild(cell);
// });

// ---------- SVG creators ----------

function createCircle() {
  const svg = createSVG();
  const circle = document.createElementNS("http://www.w3.org/2000/svg", "circle");
  circle.setAttribute("cx", "50");
  circle.setAttribute("cy", "50");
  circle.setAttribute("r", "40");
  circle.setAttribute("stroke", "black");
  circle.setAttribute("stroke-width", "15");
  circle.setAttribute("fill", "none");
  svg.appendChild(circle);
  return svg;
}

function createTriangle() {
  const svg = createSVG();
  const triangle = document.createElementNS("http://www.w3.org/2000/svg", "polygon");
  triangle.setAttribute("points", "50,10 90,90 10,90");
  triangle.setAttribute("stroke", "black");
  triangle.setAttribute("stroke-width", "15");
  triangle.setAttribute("fill", "none");
  svg.appendChild(triangle);
  return svg;
}

function createSVG() {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 100 100");
  return svg;
}

function checkGameState() {
  let diag1 = 0;
  let diag2 = 0;
  for(let i = 0; i < 3; i++) {
    let rows = boardState[i][0] + boardState[i][1] + boardState[i][2];
    let columns = boardState[0][i] + boardState[1][i] + boardState[2][i];

  if (rows === 3 || columns === 3) {
    winner = 1;
    gameOver = true;
    break;
  } else if (rows === -3 || columns === -3) {
    winner = -1;
    gameOver = true;
    break;
  }

    diag1 += boardState[i][i];
    diag2 += boardState[i][2-i];
  }
  if (diag1 == 3 || diag2 == 3) {
    winner = 1;
    gameOver = true;
  } else if (diag1 == -3 || diag2 == -3) {
    winner = -1;
    gameOver = true;
  } else if (!boardState.some(row => row.includes(0)) && !gameOver) {
    winner = 0;
    gameOver = true;
  }

  if (gameOver) {
    console.log("Winner:", winner);
    if (winner === -1) {
      gameOverTitle.textContent = "Circle won!";
    } else if (winner === 1) {
      gameOverTitle.textContent = "Triangle won!";
    } else {
      gameOverTitle.textContent = "It's a draw!";
    }
    gameOverOverlay.hidden = false;
    playAgainBtn.hidden = false;
  }
}

function resetGame() {
  // reset backend
  for (let i = 0; i < 3; i++) {
    for (let j = 0; j < 3; j++) {
      boardState[i][j] = 0;
    }
  }

  gameOver = false;
  // if (startingPlayer === winner || winner === 0) {
  //   startingPlayer *= (-1);
  //   console.log("Changed the starting Player to: ", startingPlayer);
  // }
  winner = 0;
  currentPlayer = startingPlayer;

  // reset UI
  cells.forEach(cell => {
    cell.dataset.filled = "false";
    cell.innerHTML = "";
  });

  playAgainBtn.hidden = true;
  gameOverOverlay.hidden = true;
}

playAgainBtn.addEventListener("click", resetGame);