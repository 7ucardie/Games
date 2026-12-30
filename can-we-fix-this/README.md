# Can We Fix This? (3D)

## Start it locally
ES modules do not load from `file://`, so run any static server in this folder:

    python3 -m http.server 8000      # Windows: py -m http.server 8000
    # or: npx serve -l 8000

Open http://localhost:8000. No build step and no internet needed. Requires WebGL 2.

## Files
- `js/game.js`: rules, input, HUD (rules identical to the 2D version)
- `js/view.js`: scene, light, camera, particles, animation
- `js/models.js`, `js/textures.js`: all geometry and PBR textures, generated in code
- `js/post.js`: ambient occlusion, depth of field, bloom, ACES
- `js/audio.js`: Web Audio synthesizer (unchanged)
- `vendor/`: Three.js r180 (MIT)

Quality drops automatically when frames take too long. To set it by hand, use the console: `IIDY_VIEW.quality(0..3)`.
