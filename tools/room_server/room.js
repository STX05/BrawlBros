// The rules of a room: two players who find each other by a code. Whatever one sends goes to
// the other; the server never looks at it. worker.js runs this at Cloudflare, local.js here.
//
// Sent by the server, as JSON:
//   {t: "room", code}      to the creator
//   {t: "friend"}          to both, once there are two
//   {t: "gone"}            the other one has left
//   {t: "refused", why}    "no_room", "full" or "taken"; the connection closes

// Without letters and digits that are easily mixed up.
export const LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
export const CODE_LENGTH = 5;
export const MOST_BYTES = 2048;
/** Messages a second from one player. A fight that goes through here needs about 45. */
export const MOST_MESSAGES = 200;
/** A room nobody joins closes after so long. */
export const PATIENCE_MS = 30 * 60 * 1000;

export function newCode() {
  const dice = crypto.getRandomValues(new Uint8Array(CODE_LENGTH));
  return Array.from(dice, (n) => LETTERS[n % LETTERS.length]).join("");
}

/** The code in "/join/abcde", or null. */
export function codeIn(path) {
  const code = path.match(/^\/join\/([A-Za-z0-9]{5})$/)?.[1].toUpperCase();
  return code && [...code].every((letter) => LETTERS.includes(letter)) ? code : null;
}

const say = (socket, message) => socket.send(JSON.stringify(message));

export class Room {
  /** `others(socket)` lists everybody else who is in the room. */
  constructor(others) {
    this.others = others;
    this.counts = new Map();
  }

  /** False if this player cannot come in. They have been told why. */
  enter(socket, creates, code) {
    const inside = this.others(socket).length;
    const why = creates ? (inside > 0 ? "taken" : "") : ["no_room", "", "full"][Math.min(inside, 2)];
    if (why) {
      say(socket, { t: "refused", why });
      socket.close(1000, why);
      return false;
    }
    if (creates) {
      say(socket, { t: "room", code });
    } else {
      say(socket, { t: "friend" });
      this.others(socket).forEach((other) => say(other, { t: "friend" }));
    }
    return true;
  }

  pass(socket, data) {
    const size = typeof data === "string" ? data.length : data.byteLength;
    if (size > MOST_BYTES || this.isTooFast(socket)) {
      socket.close(1008, "too much");
      this.leave(socket);
      return;
    }
    this.others(socket).forEach((other) => other.send(data));
  }

  isTooFast(socket) {
    const second = Math.floor(Date.now() / 1000);
    const count = this.counts.get(socket);
    if (count?.second !== second) {
      this.counts.set(socket, { second, messages: 1 });
      return false;
    }
    count.messages += 1;
    return count.messages > MOST_MESSAGES;
  }

  /** The room ends with the first who leaves: a code is good for one meeting. */
  leave(socket) {
    this.counts.delete(socket);
    this.others(socket).forEach((other) => {
      say(other, { t: "gone" });
      other.close(1000, "gone");
    });
  }
}
