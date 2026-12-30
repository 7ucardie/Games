# The East Wing

A first-person survival mystery in the closed wing of The Haunted House.

## Run it locally
`python3 -m http.server 8000` in this folder (Windows: `py -m http.server 8000`), then open http://localhost:8000. Double-clicking `index.html` does not work. No build step, no internet needed, WebGL 2 required.

## Files
- `js/story.js` all texts, items, puzzle answers and endings (contains spoilers)
- `js/rules.js` maze, doors, puzzles, the steward, health, saving; knows nothing about the screen
- `js/mansion.js`, `js/build.js` rooms, corridors, furniture
- `js/candlelight.js` light map for all candles
- `js/world.js`, `js/post.js` scene, light, camera effects, quality levels
- `js/creature.js`, `js/textures.js`, `js/audio.js` creature, materials, sound
- `js/family/` portraits and textures copied from the lobby
- `lib/` Three.js r176 (MIT)

Saves use the browser key `the-east-wing-save`. Add `?q=0` (best) to `?q=4` (lightest) to fix the quality level.
