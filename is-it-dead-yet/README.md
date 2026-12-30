# Is It Dead Yet? 3D

A 3D version of the 2D game, built with Three.js (WebGL 2) and plain ES modules. No build step, no internet needed.

## Start

ES modules do not load from `file://`, so run a static server in this folder: `python3 -m http.server 8000`, then open http://localhost:8000. Requires WebGL 2.

Add `?q=0`, `1`, `2` or `3` to the address to fix the quality level. Without it the game lowers quality by itself when the frame rate is low.

## Controls

| Action | Mouse or touch | Keyboard |
|---|---|---|
| Choose a tool | tap the button | 1 2 3 4 |
| Use it | hold and move on the body | hold Space |
| Dead / alive | red / green button | D / A |
| Pull the bolt | grab it and drag up slowly | hold Space |
| Relight a candle, empty the bowl | tap it | K, W |
| Drop the swinging seal | tap anywhere | Space |

## Files

- `js/rules.js` all rules and numbers; no DOM, Three.js or audio
- `js/scene.js` lights, camera, bodies, animation; `js/models.js` geometry; `js/textures.js` PBR textures; `js/post.js` post-processing
- `js/audio.js` the original synthesised sounds plus nine new ones
- `js/main.js` HUD, input, saving, automatic quality

Three.js is MIT licensed (`lib/three-LICENSE.txt`). The fonts Grenze and Grenze Gotisch use the SIL Open Font License.

After a change, raise `?v=` in `index.html`. Scores and progress are saved under `is-it-dead-yet-*`.
