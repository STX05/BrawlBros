// Just enough of Cloudflare's world to run worker.js in Node, for test.js.
import { registerHooks } from "node:module";

globalThis.__DurableObject = class {
  constructor(ctx, env) {
    this.ctx = ctx;
    this.env = env;
  }
};
registerHooks({
  resolve: (name, context, next) => (name === "cloudflare:workers" ? { url: "data:text/javascript,export const DurableObject = globalThis.__DurableObject;", shortCircuit: true } : next(name, context)),
});

class End {
  readyState = 1;
  send(data) {
    if (this.readyState !== 1) throw new Error("closed");
    const copy = typeof data === "string" ? data : data.slice().buffer ?? data.slice(0);
    setTimeout(() => this.other.receive(copy));
  }
  close() {
    if (this.readyState === 3) return;
    this.readyState = 3;
    setTimeout(() => this.other.shut());
  }
}
class Client extends End {
  receive(data) {
    if (this.readyState === 1) this.onmessage?.({ data });
  }
  shut() {
    this.readyState = 3;
    this.onclose?.();
  }
}
class Server extends End {
  receive(data) {
    if (this.readyState === 1) this.object.webSocketMessage(this, data);
  }
  // Cloudflare reports the end of every connection, also of those the server has closed itself.
  close() {
    if (this.readyState === 3) return;
    super.close();
    setTimeout(() => this.object.webSocketClose(this), 5);
  }
  shut() {
    if (this.readyState === 3) return;
    this.readyState = 3;
    this.object.webSocketClose(this);
  }
  serializeAttachment(value) {
    this.attachment = structuredClone(value);
  }
  deserializeAttachment() {
    return this.attachment ?? null;
  }
}
globalThis.WebSocketPair = class {
  constructor() {
    this[0] = new Client();
    this[1] = new Server();
    this[0].other = this[1];
    this[1].other = this[0];
  }
};
const RealResponse = globalThis.Response;
globalThis.Response = class extends RealResponse {
  constructor(body, options = {}) {
    super(body, options.status === 101 ? {} : options);
    this.webSocket = options.webSocket;
  }
};

export async function startWorker() {
  const { default: worker, RoomObject } = await import("./worker.js");
  const objects = new Map();
  const env = {
    ROOMS: {
      idFromName: (name) => name,
      get: (name) => {
        if (!objects.has(name)) {
          const sockets = [];
          const object = new RoomObject({
            getWebSockets: () => sockets.filter((socket) => socket.readyState === 1),
            acceptWebSocket: (socket) => { socket.object = objects.get(name); sockets.push(socket); },
            storage: { setAlarm: async () => {} },
          }, {});
          objects.set(name, object);
        }
        return objects.get(name);
      },
    },
  };
  return (path) => {
    // The real thing connects a moment later, too.
    const front = { send: (data) => front.end.send(data), close: () => front.end.close() };
    worker.fetch(new Request(`http://rooms${path}`, { headers: { Upgrade: "websocket" } }), env).then(({ webSocket }) => {
      front.end = webSocket;
      webSocket.onmessage = (event) => front.onmessage?.(event);
      webSocket.onclose = () => front.onclose?.();
    });
    return front;
  };
}
