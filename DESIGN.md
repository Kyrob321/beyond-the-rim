# Beyond the Rim: design notes (0.4)
**An original game.** Its own galaxy, names, characters, ships, art, writing and sound. It borrows only the general feel of
space-outlaw stories: take jobs, fix up a ship, build a name. Do not add names, characters, ships, props, logos, lines or
lookalikes from existing films or games. (Dax was remodelled on 2026-12-25 because the first look sat too close to a film villain.)

## Kyle's decisions
- Real-time action; solo against a rival; 30 to 45 minute run (2026-12-24)
- Title Beyond the Rim. The deep-sea idea was dropped, then the comic-book look was dropped (kept in `archive/0.1-comic`)
- Latest direction: realistic and gritty. The defining shot is a bounty hunter searching the lowest streets of a city planet.
  Ships and space are a way to get to places. Everything beautiful. Build every planet. Take your time.

## The world
- **Juno Marrak** (you): beacon keeper turned bounty hunter. Lantern on the shoulder, waxed coat, a debt.
- **Dax Venn** (rival): vain gambler. White wave of hair, brass eyepiece, teal coat, high mustard collar.
- **Caldrith** the city planet (the Underlight), **Ossara** salt market, **Quillon** ice refinery, **Morrow Fen** stilt town,
  **Tarn Vesk** ship-breaking coast, **Halcyon** dead beacon, **Ilvane** wind hills, **Pell Aurum** gilded moon.
- Factions: Wardens, Drift, Breakers, Keepers. Crew for hire: see MATES in `src/sim.js`.

## How a run works
Take a bounty, find traces with the lens, learn four traits, name the right person in the crowd. They yield, run or fight, and
some should be let go. Also smuggling, heists, salvage and parcels. Seven Tales wins; then a last duel with Dax on Caldrith.
8 upgrades with two tiers each. Each knockout makes the next try a little easier: fewer hired guns, and Dax keeps their wounds.

## My picks, change anytime
Keyboard, mouse and controller; one save; sharpness adjusts itself to hold a smooth picture; rain and night on Caldrith.

## Added in 0.4 (2026-12-25, "make it better" again)
- Everybody rebuilt. `blender/sculpt.py` is a small sculpting kit (distance fields, meshed at about 1.5 mm, exact normals, soft contact
  shade). `blender/folk.py` holds heads, hair, clothes, boots and gloves. `sh blender/people.sh` rebuilds people in about 45 s and
  reuses finished pieces from `blender/__pycache__/sculpt`.
- Six human faces plus Dax's own, six hairstyles, beard, brows, eye colors, varied width. Orrim, gill-necks and Mosk resculpted.
- Eyes move, blink, and settle on you when you are close. Bones added: eyeL/R, lidL/R (heads share one eye position so this works).
- Coats have lapels, plackets, pocket flaps, cuffs and folds. Leather, cloth, skin and hair are now different surfaces in the shader.
- Street life: people pair up, face each other and talk with their hands. A few pairs are already talking when you arrive.
- The lantern lifts a little in conversations so faces read.
- Source before this version: `archive/0.3-src`.

## Added in 0.3 (2026-12-25, Kyle: "make it better")
- Hunt: knowing two traits makes the lens show the target's recent footprints (38 s). Targets who would run get wary if you run,
  aim or hold the lens near them: they look back, then bolt. New lesson "Easy does it".
- Look: Juno's lantern and every shot light the street and people nearby. Calmer red and plum coats. Shade behind corner text.
- Sound: an echo for each place, and murmuring voices when people are near. All synthesized.
- Speed: glow no longer writes into the smoothed picture (full-sharpness frame 28 ms to 20 ms). Distant people use fewer triangles
  (helps memory traffic, barely helps frame time here). Sharpness only drops if dropping it helps.
- Fixes: character models freed when leaving a place; sound off on the cover stays off; stale enemy paths after a knockout;
  divide by zero when someone stands on you; lesson card no longer covers the radio.
- Source before this version: `archive/0.2-src`.

## Test results (0.4)
- Rules only: same numbers as 0.3. Robot (page opened with `?bot`): 12 of 12 won, 20 to 30 min, one stall caused by a chatting pair
  in front of the contract board. Fixed (boards and ships win the E key, nobody lingers there); then 3 of 3 won, no stalls.
- Frame time at 1638x1228 on this Mac: 14 to 20 ms in most places, Morrow Fen 18 to 27 (scenery, not people).
- Not tested: a person playing a whole run, a real controller, other computers or browsers.

## Test results (0.3)
- Rules only, 400 runs each, unchanged: good 35.7 min, okay 52.3, poor 75.4.
- Robot, final gameplay code: 12 of 12 runs won, 19 to 30 min, 0 stalls. An earlier 0.3 build had 1 stuck run and 1 with 7 stalls;
  the exact cause was never caught in the act. Two likely bugs were fixed. If a stall is reported, start there.
- Not tested: a person playing a whole run, sound judged by ear, a real controller, other computers or browsers.
