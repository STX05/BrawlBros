// The same rooms on this computer, for tests: node local.js [port] [late=ms] [relay]
//   late    every message takes so much longer
//   relay   players never learn each other's address, so everything goes through here
import { createServer } from "node:http";
import { createHash } from "node:crypto";
import { fileURLToPath } from "node:url";
import { Room, codeIn, newCode } from "./room.js";

/** One WebSocket connection, just enough of the protocol for the game. */
class Socket {
  constructor(stream, onMessage, onClose) {
    this.stream = stream;
    this.isOpen = true;
    this.waiting = Buffer.alloc(0);
    this.parts = [];
    this.onMessage = onMessage;
    this.onClose = onClose;
    stream.setNoDelay(true);
    stream.on("data", (data) => this.read(data));
    stream.on("close", () => this.end());
    stream.on("error", () => this.end());
  }

  end() {
    if (this.isOpen) {
      this.isOpen = false;
      this.stream.destroy();
      this.onClose();
    }
  }

  send(data) {
    const isText = typeof data === "string";
    this.write(isText ? 1 : 2, Buffer.from(data));
  }

  close(code, reason) {
    if (!this.isOpen) return;
    const body = Buffer.concat([Buffer.from([code >> 8, code & 255]), Buffer.from(reason)]);
    this.write(8, body);
    this.isOpen = false;
    this.stream.end();
  }

  write(kind, body) {
    if (!this.isOpen) return;
    const head = body.length < 126 ? [body.length] : [126, body.length >> 8, body.length & 255];
    this.stream.write(Buffer.concat([Buffer.from([0x80 | kind, ...head]), body]));
  }

  read(data) {
    this.waiting = Buffer.concat([this.waiting, data]);
    for (;;) {
      const all = this.waiting;
      if (all.length < 6) return;
      let size = all[1] & 127;
      let at = 2;
      if (size === 126) {
        size = all.readUInt16BE(2);
        at = 4;
      } else if (size === 127) {
        return this.end();
      }
      if (all.length < at + 4 + size) return;
      const mask = all.subarray(at, at + 4);
      const body = Buffer.from(all.subarray(at + 4, at + 4 + size)).map((byte, i) => byte ^ mask[i & 3]);
      this.waiting = all.subarray(at + 4 + size);
      const kind = all[0] & 15;
      if (kind === 8) return this.end();
      if (kind === 9) this.write(10, body);
      if (kind > 2) continue;
      if (kind > 0) this.kind = kind;
      this.parts.push(body);
      if (all[0] & 0x80) {
        const whole = Buffer.concat(this.parts);
        this.parts = [];
        this.onMessage(this.kind === 1 ? whole.toString() : whole);
      }
    }
  }
}

export function start(port, { late = 0, relay = false } = {}) {
  const rooms = new Map();
  const server = createServer((_, response) => response.end("Brawl Bros room server\n"));
  server.on("upgrade", (request, stream) => {
    const path = new URL(request.url, "http://here").pathname;
    const creates = path === "/new";
    const code = creates ? newCode() : codeIn(path);
    if (!code) return stream.end("HTTP/1.1 404 Not Found\r\n\r\n");
    const key = createHash("sha1").update(request.headers["sec-websocket-key"] + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").digest("base64");
    stream.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${key}\r\n\r\n`);
    if (!rooms.has(code)) {
      const sockets = new Set();
      rooms.set(code, { sockets, rules: new Room((socket) => [...sockets].filter((other) => other !== socket && other.isOpen)) });
    }
    const { sockets, rules } = rooms.get(code);
    let isInside = false;
    const socket = new Socket(stream, (data) => {
      if (relay && typeof data === "string") data = data.replace(/"at":\[.*?\]\]/, '"at":[]');
      if (late > 0) setTimeout(() => rules.pass(socket, data), late);
      else rules.pass(socket, data);
    }, () => {
      sockets.delete(socket);
      if (isInside) rules.leave(socket);
      if (sockets.size === 0) rooms.delete(code);
    });
    isInside = rules.enter(socket, creates, code);
    if (isInside) sockets.add(socket);
    else if (sockets.size === 0) rooms.delete(code);
  });
  return new Promise((resolve) => server.listen(port, "127.0.0.1", () => resolve(server)));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [port = "8787", ...options] = process.argv.slice(2);
  const late = Number(options.find((option) => option.startsWith("late="))?.slice(5) ?? 0);
  await start(Number(port), { late, relay: options.includes("relay") });
  console.log(`rooms at ws://127.0.0.1:${port}`);
}
