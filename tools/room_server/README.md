# Room server

Lets two friends find each other by a code of five letters. It introduces their computers to
each other; the fight itself then runs directly between them. If their routers do not allow
that, everything goes through this server instead. It stores nothing.

## Put it online (once)

Needs Node and a free account at [Cloudflare](https://dash.cloudflare.com/sign-up). In this folder:

```powershell
npx wrangler login
```

```powershell
npx wrangler deploy
```

The second command ends with an address such as `https://brawl-bros-rooms.<your name>.workers.dev`.
Put it into `project.godot`, with `wss` instead of `https`:

```ini
[brawl_bros]

online/room_server="wss://brawl-bros-rooms.<your name>.workers.dev"
```

Then export the game and give that version to your friends. Everybody needs the same one.

Cloudflare's free plan allows 100,000 requests a day, and counts 20 messages as one. Meeting
costs next to nothing. A fight that has to go through the server sends about 80 messages a
second, which is enough for some hours a day. See their [prices](https://developers.cloudflare.com/durable-objects/platform/pricing).

## Try it on this computer

```powershell
node tools/room_server/local.js 8787
```

Then start the game twice, each with `-- server=ws://127.0.0.1:8787` at the end of the command.
`late=80` delays every message by so many milliseconds, `relay` closes the direct way.

## Files

`room.js` has the rules, `worker.js` runs them at Cloudflare, `local.js` here.
`node test.js` tests both, with `fake_cloudflare.js` in place of the real thing.
