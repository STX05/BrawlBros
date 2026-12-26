# Online Play Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Two friends fight over the internet with a room code, and own keys feel as they do offline.

**Architecture:** `Match3D.tick()` runs a whole tick without the physics engine or timers, and its state can be saved and restored. `Rollback` runs it from both players' keys, guesses missing ones and corrects. `Online` (autoload) and `OnlineLink` connect two games through the room server.

**Tech Stack:** Godot 4.8, typed GDScript, `PacketPeerUDP`, `WebSocketPeer`; the server is plain JavaScript (Cloudflare Worker with a Durable Object, or Node).

**Spec:** `docs/superpowers/2026-12-26-online-play.md`

## Global Constraints

- Offline play must not change: the scripted fights recorded before the change have the same health, states and steps after it.
- Key delay 2 ticks, at most 8 ticks of guessing, 60 ticks a second.
- No plugins and no downloads in the game. No commits; the user commits.
- Untrusted packets: never `bytes_to_var_with_objects`, check sizes and ranges.
- Existing rules of `CLAUDE.md` hold: names by clip, no look loaded in a menu, buttons reachable by keys.

## Review Focus

- Keys pressed and let go within one tick, or while a tick waits: must still count (Task 3).
- Lost, doubled or late packets, and packets of the match before: no effect on the result (Tasks 3, 4).
- A friend who closes the game in the middle of a scene or while loading: told within 8 s, never stuck (Task 6).
- A wrong, lower-case or full room code: a clear text, and another try is possible (Task 5).
- The room server is gone during a fight over a direct connection: the fight goes on (Task 6).

## Tasks

### Task 1: One tick without physics engine and timers
**Files:** modify `scripts/3d/fighter/fighter_3d.gd`, `scripts/3d/combat/{hitbox_3d,hurtbox_3d,projectile_3d}.gd`, their scenes, `scripts/3d/match/match_3d.gd`; create `scripts/3d/combat/box_3d.gd`.
**Produces:** `Match3D.tick(delta)`, `Fighter3D.tick(delta)`, `Projectile3D.tick(delta)`, `Match3D.shots: Array[Projectile3D]`, `Match3D.Phase`; `Box3D.touches(other) -> bool`.
- [x] Record scripted fights with the old code (health, meter, state, step, position per tick; all nine fighters).
- [x] Rebuild; the recordings match.
- [x] Smoke test parts all pass as before.

### Task 2: Save and restore
**Files:** create `scripts/online/journal.gd`, `scripts/online/snapshot.gd`; modify the scripts of Task 1, `fighter_model_3d.gd`, the controllers.
**Produces:** `Match3D.save() -> Array`, `Match3D.restore(state: Array)`, `Match3D.replaying: bool`, `Snapshot.pack/unpack`, `STATE`/`NOT_STATE` lists.
- [x] Test: every variable of a script with state is in one of its two lists.
- [x] Test: save, play 8 ticks, restore, play them again: the same state, for all fighters.

### Task 3: Rollback
**Files:** create `scripts/online/rollback.gd`, `scripts/3d/fighter/net_controller_3d.gd`, `scripts/online/key_sampler.gd`, `tests/rollback_3d.{gd,tscn}`.
**Produces:** `Rollback.new(match, me, link)`, `advance(keys: int)`, `NetController3D.take(before: int, now: int)`.
- [x] Test: fights with late, lost and doubled packets have the same state at every tick as without delay, ultimates included.
- [x] Test: a state made different on purpose is repaired by the creator's.

### Task 4: Link
**Files:** create `scripts/online/online_link.gd`.
**Produces:** `send(PackedByteArray)`, `poll() -> Array[PackedByteArray]`, `is_direct`, `silence() -> float`.
- [x] Test: strangers' packets, too short and too long ones are dropped; the path changes to the relay when the direct one is silent.

### Task 5: Room server
**Files:** create `tools/room_server/{room,worker,local,test}.js`, `wrangler.toml`, `README.md`.
**Produces:** `/new`, `/join/<code>`; JSON for the introduction, binary passed on.
- [x] `node tools/room_server/test.js`: create, join, wrong code, full room, leaving, big and too many messages.

### Task 6: Menus and flow
**Files:** create `scripts/autoload/online.gd`, `scripts/ui/online_menu.gd`, `scenes/ui/online.tscn`; modify main menu, character select, result screen, pause menu, `Game`.
- [x] Test with two processes and bad connections: room, picks, two rounds, rematch, change fighters, leaving, a killed process.
- [x] Screenshots of every new screen; `_unreachable()` finds nothing.

### Task 7: Everything
- [x] Full smoke suite, balance run without errors, `CLAUDE.md`, Windows export preset.
