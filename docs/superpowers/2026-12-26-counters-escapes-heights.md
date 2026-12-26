# Counter hits, escapes from grabs, and a purpose for every height

**Why:** measured against the Tekken 8 data, the timing of the game was right, but reward and risk were missing: hitting
into an attack paid nothing, a grab that had caught someone could not be answered, and upper hits were middle ones that
can be ducked. Agreed on 2026-12-26.

## Rules
- **Counter hit:** a heavy attack or pair that hits someone whose own attack has not finished striking stuns at once,
  long enough for a light attack to follow for certain. A pair that knocks down does so as before. Only blows count, not
  shots, grabs, specials or light attacks. "COUNTER" shows on the side of whoever landed it.
- **Escape:** a punch key within 15 frames of being caught by a grab breaks free. The first attack key decides: a kick, or
  a key that comes too late, wastes the only try. Nobody is hurt, both are pushed apart and are ready at the same time.
  A throw that answers an attack (Sprawl Counter) cannot be escaped.
- Suplex, Shove Throw and Ankle Pick, which used to hurt on contact, now hold on for these 15 frames first.
- **Upper hits** leave the attacker 4 frames better off when blocked: a light one +1, a heavy one -5. Ducking still avoids them.
- **Lower hits** go under upper hits from the 4th frame on, and do 70 % damage. They stay as fast as the others. Moves
  that are always low keep the damage in their data, and so do shots, which can be seen coming, and hits on the floor.
- The computer escapes about a third of all grabs (`escape_chance`).

## Approach
All of it is rules in `Fighter3D`, with one constant each, so that it holds for all nine fighters. The alternative, fields
in every `MoveData`, would allow counter hits for chosen moves only, as Tekken has them, but means tuning some 190 moves
by hand. That can follow later, together with a risk of its own for each move.

## Tasks
1. Tests: new part `answers`. 2. Counter hits. 3. Escapes and the hold. 4. Heights. 5. Computer, "COUNTER" and "ESCAPED",
controls screen. 6. Whole suite, pictures, balance before and after.
