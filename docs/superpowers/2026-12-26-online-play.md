# Online play

Two friends fight each other over the internet, each on their own PC. Approved on 2026-12-26: "Just friends".

## What the players get

- **Online** in the main menu. One creates a room and gets a code of five letters, the other types it in.
- Each picks their own fighter, the creator of the room picks the stage. Both use player 1's keys.
- Own keys act after 2 ticks (33 ms). The other player's next keys are guessed; a wrong guess is corrected by going back and playing the last moments again.
- No pausing. Esc offers to leave. Whoever leaves or loses the connection loses; the other one is told.
- Afterwards: rematch (both must want it), change fighters, or leave.
- Both need the same version of the game; otherwise it says so.

Not included: matching strangers, ranks, spectators, protection against cheating, more than two players.

## Approaches

| Way | For | Against |
|---|---|---|
| **Go back and correct (chosen)** | Own keys feel the same as offline, whatever the distance | The whole state of a fight has to be saved and restored |
| Wait for the other one's keys | Little to build | Every punch comes late: 60 ms of delay are 4 of the 10 frames of a jab |
| One PC decides everything | Little to build | Only the guest waits, which is unfair |

| Connection | For | Against |
|---|---|---|
| **Direct, a small room server introduces them and passes packets on if that fails (chosen)** | Codes, no router settings, no plugin | Somebody has to put the server online once |
| Steam | Finds friends by itself | A fee, a release there, and everyone needs Steam |
| Typing in an IP address | No server | Needs settings in the router |

## How it works

- **The same fight on both PCs.** The rules contain no dice, so the keys of both players decide everything. Only keys travel, 60 times a second, each packet repeating those that may have been lost.
- **One tick, one function.** `Match3D` drives fighters and projectiles itself, in a fixed order. Offline and online use the same code.
- **No physics engine in the rules.** Its overlaps only change once per frame, so they cannot be played again. The floor is flat and boxes only turn around the vertical axis, which takes a few lines.
- **Rounds count ticks**, not seconds of a timer.
- **Sounds, sparks and texts** are not repeated when moments are played again (`Journal`). K.O. and the end of a round wait until they are certain.
- **Ultimates' scenes are never played again.** Keys do nothing in them. Both PCs wait for each other for a moment before one begins and after it ends.
- **If the two fights ever differ**, which different processors could cause, the creator's version is sent over and taken.
- **The link** is one UDP socket. It asks a public STUN server for its own address, both send to each other at once, and if nothing arrives within a few seconds everything goes through the room server.
- **The room server** is a Cloudflare Worker (`tools/room_server`), free for this size. The same rules run in Node for tests. It keeps nothing.

Friends who play together can see each other's IP address, as in any direct connection.
