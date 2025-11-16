// --- State Variables ---
let pdf = null;      // Loaded PDF object
let pageNum = 1;     // Current page
let scale = 1.0;     // Zoom level
let panX = 0;        // Horizontal pan
let panY = 0;        // Vertical pan

// --- Canvas Setup ---
const canvas = document.getElementById("pdf-canvas");
const ctx = canvas.getContext("2d");

// --- File Upload Handler ---
document.getElementById("file-input").addEventListener("change", (e) => {
  const file = e.target.files[0];
  const reader = new FileReader();

  reader.onload = function () {
    const typedarray = new Uint8Array(this.result);

    // Load PDF using pdfjsLib (defined in index.html)
    pdfjsLib.getDocument(typedarray).promise.then((loadedPdf) => {
      pdf = loadedPdf;
      pageNum = 1;
      scale = 1.0;
      panX = 0;
      panY = 0;

      renderPage();
    });
  };

  reader.readAsArrayBuffer(file);
});

// --- Render a Page ---
function renderPage() {
  if (!pdf) return;

  pdf.getPage(pageNum).then((page) => {
    const viewport = page.getViewport({ scale });

    // Reset transforms and clear
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Resize canvas to page size
    canvas.width = viewport.width;
    canvas.height = viewport.height;

    // Apply pan translation
    ctx.setTransform(1, 0, 0, 1, panX, panY);

    // Render the PDF page
    page.render({
      canvasContext: ctx,
      viewport,
    });
  });
}

// --- Control Functions (Externally Callable) ---

// Move to next page
window.nextPage = function () {
  if (pdf && pageNum < pdf.numPages) {
    pageNum++;
    renderPage();
  }
};

// Move to previous page
window.prevPage = function () {
  if (pdf && pageNum > 1) {
    pageNum--;
    renderPage();
  }
};

// Zoom the page (percent = scale factor, e.g., 1.2)
window.zoom = function (percent) {
  scale = percent;
  renderPage();
};

// Pan the canvas (dx, dy)
window.pan = function (dx, dy) {
  panX += dx;
  panY += dy;
  renderPage();
};

//just tests that the functions work
//doesn't actually needs these 
//does test with the websocket 
document.getElementById("next-btn").addEventListener("click", () => window.nextPage());
document.getElementById("prev-btn").addEventListener("click", () => window.prevPage());
const zoomSlider = document.getElementById("zoom-range");
zoomSlider.addEventListener("input", (e) => {
  const newScale = parseFloat(e.target.value);
  window.zoom(newScale); // calls your zoom function
});

window.addEventListener("keydown", (e) => {
  const panAmount = 20; // pixels per key press

  switch (e.key) {
    case "ArrowUp":
      window.pan(0, -panAmount); // move up
      break;
    case "ArrowDown":
      window.pan(0, panAmount);  // move down
      break;
    case "ArrowLeft":
      window.pan(-panAmount, 0); // move left
      break;
    case "ArrowRight":
      window.pan(panAmount, 0);  // move right
      break;
  }
});

