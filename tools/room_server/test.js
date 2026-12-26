// node test.js
// The rules of a room, once in the local server and once in the worker with a stand-in for
// Cloudflare's part of it.
import assert from "node:assert/strict";
import { start } from "./local.js";
import { startWorker } from "./fake_cloudflare.js";
import { MOST_BYTES, MOST_MESSAGES } from "./room.js";

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

/** A player that keeps everything it is told. */
function join(open, path) {
  const player = { told: [], closed: false };
  player.socket = open(path);
  player.socket.binaryType = "arraybuffer";
  player.socket.onmessage = ({ data }) => player.told.push(typeof data === "string" ? JSON.parse(data) : new Uint8Array(data));
  player.socket.onclose = () => (player.closed = true);
  player.next = async () => {
    for (let i = 0; i < 200 && player.told.length === 0; i++) await wait(5);
    return player.told.shift();
  };
  return player;
}

async function check(name, open) {
  const host = join(open, "/new");
  const { t, code } = await host.next();
  assert.equal(t, "room");
  assert.match(code, /^[A-HJ-NP-Z2-9]{5}$/);

  const stranger = join(open, "/join/ZZZZZ");
  assert.deepEqual(await stranger.next(), { t: "refused", why: "no_room" });
  await wait(30);
  assert.ok(stranger.closed);

  const guest = join(open, `/join/${code.toLowerCase()}`);
  assert.deepEqual(await guest.next(), { t: "friend" });
  assert.deepEqual(await host.next(), { t: "friend" });

  const third = join(open, `/join/${code}`);
  assert.deepEqual(await third.next(), { t: "refused", why: "full" });
  await wait(30);
  assert.equal(host.told.length + guest.told.length, 0, "whoever is refused does not end the room by leaving");

  host.socket.send(JSON.stringify({ t: "hello", at: [["10.0.0.1", 5]] }));
  assert.deepEqual(await guest.next(), { t: "hello", at: [["10.0.0.1", 5]] });
  guest.socket.send(new Uint8Array([1, 2, 255]));
  assert.deepEqual(await host.next(), new Uint8Array([1, 2, 255]));
  guest.socket.send(new Uint8Array(900).fill(7));
  assert.equal((await host.next()).length, 900);
  assert.equal(host.told.length + guest.told.length, 0, "the third player's visit is not noticed");

  guest.socket.close();
  assert.deepEqual(await host.next(), { t: "gone" });
  const late = join(open, `/join/${code}`);
  assert.deepEqual(await late.next(), { t: "refused", why: "no_room" });

  for (const flood of [(s) => s.send(new Uint8Array(MOST_BYTES + 1)), (s) => { for (let i = 0; i < MOST_MESSAGES * 3; i++) s.send("x"); }]) {
    const one = join(open, "/new");
    const two = join(open, `/join/${(await one.next()).code}`);
    await two.next();
    await one.next();
    two.socket.onmessage = null;
    flood(one.socket);
    await wait(150);
    assert.ok(one.closed, "too much closes the connection");
    assert.ok(two.closed, "and the room");
  }
  console.log(`ok   ${name}`);
}

const port = 18787;
const server = await start(port);
await check("local server", (path) => new WebSocket(`ws://127.0.0.1:${port}${path}`));
assert.equal((await fetch(`http://127.0.0.1:${port}/`)).status, 200);
await check("worker", await startWorker());
server.close();
process.exit(0);
