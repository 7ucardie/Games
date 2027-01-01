# The Endless Stairs

Can you make your way down? A spiral staircase without a bottom, one step at a time.

- **Test:** tap a step (or press Space) to try it with your toe. A knock is safe, a creak is only old, a sharp crack means rotten. The word appears on screen too, so you can play without sound.
- **Step or skip:** tap the same step again, or press S. Skip one with D. E tests the step after next.
- **Candle:** it burns down, faster the deeper you go. Fresh ones hang on the wall every 14 steps. In the dark, something reaches you.
- **Lives:** twice you catch the railing. The third time you fall.
- **Jump scares** can be switched off in the menu.

There are never two rotten steps in a row, so there is always a way down.

## Files

- `js/rules.js`: all rules, without any drawing
- `js/game.js`: input, camera, HUD and scares
- `js/world.js`: staircase, walls, light, effects
- `js/body.js`: your own hand with the candle, and your legs (`hand.bin`, `leg.bin`, made by `tools/hand/make.sh`)
- `js/audio.js`: synthesized sound

After a change, raise the version number in `index.html`.
