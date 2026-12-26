// The room server at Cloudflare. Every room is a Durable Object, named by its code. It sleeps
// while nobody sends anything, and stores nothing.
import { DurableObject } from "cloudflare:workers";
import { Room, codeIn, newCode, PATIENCE_MS } from "./room.js";

export class RoomObject extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.room = new Room((socket) => this.ctx.getWebSockets().filter((other) => other !== socket && other.readyState === 1));
  }

  async fetch(request) {
    const url = new URL(request.url);
    const creates = url.pathname === "/new";
    const [client, server] = Object.values(new WebSocketPair());
    this.ctx.acceptWebSocket(server);
    if (this.room.enter(server, creates, url.searchParams.get("code"))) {
      server.serializeAttachment("inside");
      if (creates) await this.ctx.storage.setAlarm(Date.now() + PATIENCE_MS);
    }
    return new Response(null, { status: 101, webSocket: client });
  }

  /** Those who were refused are heard here, too, until their connection has ended. */
  isInside(socket) {
    return socket.deserializeAttachment() === "inside";
  }

  webSocketMessage(socket, data) {
    if (this.isInside(socket)) this.room.pass(socket, data);
  }

  webSocketClose(socket) {
    if (this.isInside(socket)) this.room.leave(socket);
  }

  webSocketError(socket) {
    this.webSocketClose(socket);
  }

  /** Nobody has come. */
  alarm() {
    const sockets = this.ctx.getWebSockets();
    if (sockets.length < 2) {
      sockets.forEach((socket) => socket.close(1000, "nobody came"));
    }
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.headers.get("Upgrade") !== "websocket") {
      return new Response("Brawl Bros room server\n");
    }
    const code = url.pathname === "/new" ? newCode() : codeIn(url.pathname);
    if (!code) {
      return new Response("No such place\n", { status: 404 });
    }
    url.searchParams.set("code", code);
    return env.ROOMS.get(env.ROOMS.idFromName(code)).fetch(new Request(url, request));
  },
};
