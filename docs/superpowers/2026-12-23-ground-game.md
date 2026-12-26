# Stun rules and the ground game

**Why:** light attacks should not lock a player in place, and a knockdown should be part of the fight instead of a
pause. Agreed on 2026-12-23.

## Rules
- **Set:** three clean light or heavy attacks in a row (direction moves count as heavies). Only the third stuns, or
  knocks down if the move does that. A block, or a second without a hit, starts the count again. An attack that
  connects twice counts once.
- The first two do damage, a small push and make the victim flinch: since 2026-12-26 this stops their own attack, and
  they cannot act until the attacker is ready again (about 6 frames later), but they can guard after 8 frames. In the
  air they keep control, as before.
- Since 2026-12-26, after Tekken: light attacks strike in frame 10, heavy ones and pairs from 12 (at first 15),
  lower hits too. Whoever goes on attacking after a blocked lower hit runs into a jab, after others not. Combos do 100, 70, 50,
  40 and then 30 percent. The numbers are constants in `Fighter3D`.
- Skills, specials and ultimates stun and knock down as before.
- **On the floor** a fighter stays down until they press something:
  up = stand, left / right = roll that way and stand, light / heavy = Rising Kick (pushes away) and stand.
- **Hitting someone on the floor:** only lower attacks, and moves that travel along the floor (`hits_floor`: Sliding
  Tackle, Frost Sweep). Half damage, no stun, no bounce. Middle and upper attacks, grabs and ultimates miss.
- Rolls are safe, the Rising Kick is safe until it has struck, and nobody is protected
  once they stand (since 2026-12-24): they can be hit at once, and block at once.
- The computer uses all of it. The training dummy gets up by itself after a second, and so does anyone once the round is over.

## Approach
`Fighter3D` counts the set on the victim's side; attacks and projectiles carry the number of the attack they belong to.
Alternatives: a stun flag on every light and heavy in the nine data files (cannot express "third in a row" across
light and heavy), or a separate class for the floor (would need most of `Fighter3D`'s private state).
Roll and Rising Kick are the same for everyone: clips in `common()` of `tools/rig3d/clips.py`, move data in
`assets/fighters/shared/rising_kick.tres`.

## Tasks
1. Set counting, push and flinch. 2. Floor state, roll, Rising Kick. 3. Lower hits on the floor. 4. Clips, rebuilt models.
5. Computer, dummy, controls screen. 6. Tests (new part `floor`), whole suite, pictures, balance.
