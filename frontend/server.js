const http = require("http");

const server = http.createServer((req, res) => {
  res.writeHead(200, { "Content-Type": "application/json" });
  res.end(JSON.stringify({ message: "Frontend placeholder is running" }));
});

server.listen(3000, "0.0.0.0", () => {
  console.log("Frontend placeholder listening on port 3000");
});
