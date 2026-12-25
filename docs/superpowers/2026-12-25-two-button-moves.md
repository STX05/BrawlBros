# Six buttons and two-button moves

> Changed later the same day: Mo's O+K is a stance now, Belal's special is Total Blackout (Kernel Panic is his ultimate), Soul Swap leaves Rabaa open, and Abu Meshal has a diamond sword and a bow (Diamond Slash, Multishot, Arrow Volley, Sweeping Edge, Diamond Lunge). See [2026-12-25-ultimate-scenes.md](2026-12-25-ultimate-scenes.md).

**Why:** a whole new move set: three punches, three kicks, and a new attack for every two of them pressed together.
Agreed on 2026-12-25. Belal is built first, completely, so that he can be played before the other eight follow.

## Buttons
| | Player 1 | Player 2 |
|---|---|---|
| Light punch 1, light punch 2, heavy punch | U I O | Numpad 4 5 6 |
| Light kick 1, light kick 2, heavy kick | J K L | Numpad 1 2 3 |
| Ultimate | Space | Numpad 0 |

Moves are named after player 1's keys everywhere in the code: `u`, `i`, `o`, `j`, `k`, `l`, `ui`, `uo` ...

## Rules
- The first key starts its own attack at once, so nothing gets slower. The second one within 0.07 s turns it into the
  combination. A combination that is missing, cooling down or too expensive leaves the single attack alone.
- `u i j k` are light, `o l` heavy. A hit can be cancelled: light > heavy > combination > special (`ol`). Up to three
  lights follow each other, in any order. Light and heavy attacks still stun on the third clean hit in a row only.
- Toward and away with a punch still give the direction moves, and so does any key out of a run or a backdash.
- Up and down only choose the height. Moves for a certain height (`uj` is always low) say so in their data.
- `ol` costs half the bar. Any key gets up with the rising kick.

| Keys | Job | Keys | Job |
|---|---|---|---|
| ui | quick stun | ij | guard breaker: a block does not stop its last hit |
| uo | long reach | ik | trick of this fighter alone |
| io | big hit, knocks down | il | also hits someone lying on the floor |
| uj | low hit | jk | fast kicks |
| uk | homing | jl | pushes far away |
| ul | closes in | kl | big jumping attack, knocks down |
| oj | grab | | |
| ok | escape or defence | | |
| ol | special | | |

## Moves
(old) = has existed before. Descriptions of the new ones follow below.

| | Ninja | Wrestler | Elemental | Soldier | Mo | Belal | Sami | Rabaa | AbuMeshal |
|---|---|---|---|---|---|---|---|---|---|
| ui | Twin Draw | Thunder Clap | Steam Burst | Flash Pop | Dirty Boxing | Phone Shock (old) | Brass Flurry | Binding Rune | Stun Baton |
| uo | Shuriken (old) | Ground Stomp | Fireball (old) | Rifle Burst (old) | Teep Kick | Data Spike | Chevy Bolt (old) | Little Dragon (old) | Plasma Rifle (old) |
| io | Moon Splitter | Powerbomb | Magma Fist | Grenade (old) | Spinning Hammerfist | Overcharge (old) | Twin Fang (old) | Rune Eruption (old) | Power Gauntlet (old) |
| uj | Shadow Sweep | Chop Block | Tidal Wave (old) | Rifle Sweep | Calf Kick (old) | Cable Trip | Hubcap Roll | Serpent Rune | Laser Sweep |
| uk | Dash Strike (old) | Spinning Handstand (old) | Cyclone (old) | Rocket Launcher (old) | Elbow Strike (old) | Brain Hack (old) | Dagger Rush (old) | Gravity Well (old) | Strike Drone (old) |
| ul | Flash Step | Flying Press (old) | Flame Dash | Minigun (old) | Double Leg Takedown (old) | Lag Step | Hood Slide | Dragon Ride | Energy Blade (old) |
| oj | Shadow Throw | Suplex (old) | Undertow | Combat Throw | Ankle Pick (old, becomes a grab) | Clinch Shock | Collar Crusher | Levitate Slam | Magnet Grab |
| ok | Smoke Escape (old) | Shove Throw (old) | Rock Wall (old) | Claymore | Sprawl Counter | Firewall (old) | Bolt Drop (old) | Blink (old) | Energy Shield |
| ol | Whirlwind Blade (old) | Blazing Tackle (old) | Four Element Orb (old) | Missile Barrage (old) | Cage Blitz (old) | **Kernel Panic** | Bolt Rampage (old) | Meteor Storm (old) | Hyper Beam (old) |
| ij | Hilt Breaker | Double Axe Handle | Rock Ram | Breaching Charge | Guard Splitter | Password Crack | Crowbar | Seal Breaker | Piston Punch |
| ik | Shadow Clone | Iron Body | Ice Patch | Airstrike | Fake Shot | Virus | Nitro | Soul Swap | Sentry Turret |
| il | Falling Point | Elbow Drop | Geyser | Boot Stomp | Ground and Pound | Blue Screen | Tire Drop | Falling Star | Gravity Boots |
| jk | Swallow Kicks | Stomp Combo | Ember Steps | Drill Kicks | Switch Kicks | Shuffle Kicks | Street Kicks | Dancing Sparks | Servo Kicks |
| jl | Wall Kick | Mule Kick | Air Cannon | Door Kick | Spinning Back Kick | Disconnect | Exhaust Kick | Repel | Jet Kick |
| kl | Crescent Kick | Flying Heel Kick | Phoenix Kick | Paratrooper Drop | Flying Switch Knee | Reboot Kick | Burnout | Dragon Tail | Rocket Axe Kick |

- **Ninja:** Twin Draw two crossing cuts, stun. Moon Splitter two-handed overhead cut. Shadow Sweep spinning blade at the
  ankles. Flash Step cuts through and ends behind them. Shadow Throw rolls over their back and throws. Hilt Breaker sword
  handle. Shadow Clone a copy runs in and cuts first. Falling Point drops blade first. Swallow Kicks three, low to high.
  Wall Kick off their chest, flips back. Crescent Kick high spinning jump kick.
- **Wrestler:** Thunder Clap both ears, stun. Ground Stomp shockwave along the floor. Powerbomb a second grab. Chop Block
  shoulder into the knees. Double Axe Handle both fists down. Iron Body hits cannot interrupt for a few seconds. Elbow Drop.
  Stomp Combo two shin stomps and a knee. Mule Kick turns and kicks backward. Flying Heel Kick jumping spin.
- **Elemental:** Steam Burst fire and water palms clash, stun. Magma Fist burning stone fist that erupts. Flame Dash shoulder
  first on a jet of fire. Undertow a water arm drags them in and flips them behind. Rock Ram stone pillar. Ice Patch slows
  whoever walks on it. Geyser from below. Ember Steps three burning kicks. Air Cannon kicks a ball of air. Phoenix Kick
  leaps in flames, spinning.
- **Soldier:** Flash Pop close flashbang, stun. Rifle Sweep stock at the legs. Combat Throw vest, knees, hip throw. Claymore
  hops back and leaves a mine. Breaching Charge blows the guard open. Airstrike red smoke, bombs two seconds later. Boot
  Stomp. Drill Kicks two shin kicks and a knee. Door Kick. Paratrooper Drop lands with both boots.
- **Mo:** Dirty Boxing holds the neck, two short uppercuts, stun. Teep Kick long push kick. Spinning Hammerfist. Sprawl Counter
  slams an attacker face down. Guard Splitter uppercut between the arms. Fake Shot fakes a takedown, comes up with a hook.
  Ground and Pound. Switch Kicks left and right to the ribs. Spinning Back Kick. Flying Switch Knee.
- **Belal:** Data Spike fast straight spike of code. Cable Trip whips a charging cable around the ankles. Lag Step glitches
  forward and appears mid-hook. Clinch Shock ties them up, shocks, shoves down. Password Crack three fast punches, the last
  opens the guard. Virus slows for three seconds. Blue Screen an error screen falls on them. Shuffle Kicks two quick low
  kicks. Disconnect a glitch burst throws them back. Reboot Kick disappears, comes back in the air kicking down.
- **Sami:** Brass Flurry three knuckle punches, the last stuns. Hubcap Roll along the floor. Hood Slide over a car hood, feet
  first. Collar Crusher headbutt and throw. Crowbar pries the guard open. Nitro faster for four seconds. Tire Drop. Street
  Kicks two shin kicks and a knee. Exhaust Kick with flames. Burnout spinning jump kick with tire smoke.
- **Rabaa:** Binding Rune snaps shut, stun. Serpent Rune a snake of light on the ground. Dragon Ride into them. Levitate Slam.
  Seal Breaker rune palm. Soul Swap trades places. Falling Star small meteor. Dancing Sparks three light kicks. Repel ring of
  force. Dragon Tail flips while a tail whips down.
- **AbuMeshal:** Stun Baton. Laser Sweep across the feet. Magnet Grab pulls in and slams. Energy Shield stops one hit and pushes
  away. Piston Punch loads, then fires. Sentry Turret shoots for a few seconds. Gravity Boots lands on them. Servo Kicks
  three. Jet Kick. Rocket Axe Kick.

**Kernel Panic** (Belal's special, asked for by the user): the whole scene turns into a terminal, in which he summons Linux
penguins that hit the opponent one after the other. The last and biggest one knocks them down, then the arena comes back.

## Approach
All moves of a fighter are in one dictionary, `FighterData.moves`, by their keys. The alternative, a property per move as
before, would have needed 21 of them and a list of names wherever something goes through all moves.

Waiting a few frames for a second key before anything starts would have been simpler, but every punch would come later.

The three plain kicks are the same for everyone (`assets/fighters/shared`), like the rising kick, until a fighter gets
their own. A fighter without a move on some keys simply does not have it.

## Tasks
1. Keys, data, cancels, computer, controls screen, tests. 2. Guard breaker, slowing, warping, shots that find their target.
3. Belal's moves: data, clips, effects, sounds. 4. Kernel Panic: terminal and penguins. 5. Whole suite, pictures, balance.
6. The other eight, one after the other, once the user has played Belal.
