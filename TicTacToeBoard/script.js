const cells = document.querySelectorAll(".cell");
let currentPlayer = "circle";

function enterFullscreen() {
  if (!document.fullscreenElement) {
    document.documentElement.requestFullscreen().catch(() => {});
  }
}

// Enter fullscreen on first user interaction (required by browsers)
document.addEventListener("touchstart", enterFullscreen, { once: true });
document.addEventListener("click", enterFullscreen, { once: true });

const board = document.getElementById("board");

cells.forEach(cell => {
    cell.className = "cell";
    cell.dataset.filled = "false";
    cell.addEventListener("click", () => {
        if (cell.dataset.filled === "true") return;
        else {
            if (currentPlayer === "circle") {
                cell.appendChild(createCircle());
                currentPlayer = "triangle";
            } else {
                cell.appendChild(createTriangle());
                currentPlayer = "circle";
            }
        }
        cell.dataset.filled = "true";
    });
    board.appendChild(cell);
});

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
