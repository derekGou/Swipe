// Connect to WebSocket server
const ws = new WebSocket("ws://localhost:8080"); // change port if needed

ws.onopen = () => {
  console.log("WebSocket connected");
};

ws.onclose = () => {
  console.log("WebSocket disconnected");
};

ws.onerror = (err) => {
  console.error("WebSocket error:", err);
};

// Listen for incoming messages
ws.onmessage = (event) => {
  let msg;
  try {
    msg = JSON.parse(event.data);
  } catch (e) {
    console.error("Invalid JSON received:", event.data);
    return;
  }

  // Call the correct function on the viewer
  switch (msg.cmd) {
    case "next":
      window.nextPage();
      break;
    case "prev":
      window.prevPage();
      break;
    case "zoom":
      if (typeof msg.value === "number") window.zoom(msg.value);
      break;
    case "pan":
      if (typeof msg.dx === "number" && typeof msg.dy === "number") {
        window.pan(msg.dx, msg.dy);
      }
      break;
    default:
      console.warn("Unknown command:", msg.cmd);
  }
};
