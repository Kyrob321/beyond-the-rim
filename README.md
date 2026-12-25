# Beyond the Rim (0.3)
An original space-outlaw game. Open `dist/beyond-the-rim.html` in a browser. Nothing to install, works offline. Keep `dist/data` beside it.
- `npm install` once, then `npm run build` rebuilds the game from `src/`
- `./bake.sh ossara quillon ...` rebuilds worlds in Blender; `blender/people.py` rebuilds the people
- `npm test` plays 1,200 runs of the rules without graphics. `test/dev/` holds the robot player and viewing helpers
- Numbers and writing: `src/sim.js`. Decisions: `DESIGN.md`
