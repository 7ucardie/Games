<h1 align="center">The Haunted House</h1>

<p align="center">
  <a href="https://games.evandervecht.nl/">
    <img alt="Play now" src="https://img.shields.io/badge/play-now-A8481A?style=for-the-badge">
  </a>
  <a href="games.json">
    <img alt="Number of games" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2F7ucardie%2FGames%2Fmain%2Fgames.json&query=%24.length&label=games&color=673AB7&style=for-the-badge">
  </a>
  <a href="https://github.com/7ucardie/Games/deployments">
    <img alt="GitHub Pages" src="https://img.shields.io/github/deployments/7ucardie/Games/github-pages?label=pages&style=for-the-badge">
  </a>
  <a href="https://github.com/7ucardie/Games/issues">
    <img alt="GitHub Issues" src="https://img.shields.io/github/issues/7ucardie/Games?color=F44336&style=for-the-badge">
  </a>
  <a href="https://github.com/7ucardie/Games/stargazers">
    <img alt="GitHub Stars" src="https://img.shields.io/github/stars/7ucardie/Games?color=FFEB3B&style=for-the-badge">
  </a>
  <a href="https://github.com/7ucardie/Games/forks">
    <img alt="GitHub Forks" src="https://img.shields.io/github/forks/7ucardie/Games?color=2196F3&style=for-the-badge">
  </a>
</p>
<p align="center">
  <img alt="JavaScript, no build step" src="https://img.shields.io/badge/JavaScript-no%20build%20step-F7DF1E.svg?logo=javascript&logoColor=black&style=for-the-badge">
  <img alt="Three.js r180" src="https://img.shields.io/badge/Three.js-r180-000000.svg?logo=threedotjs&logoColor=white&style=for-the-badge">
  <img alt="WebGL 2" src="https://img.shields.io/badge/WebGL-2-990000.svg?logo=webgl&logoColor=white&style=for-the-badge">
  <img alt="Web Audio, sounds made in code" src="https://img.shields.io/badge/Web%20Audio-sounds%20made%20in%20code-009688.svg?style=for-the-badge">
</p>

[![A haunted house with lit windows in front of a huge full moon](lobby/img/spookhuis.jpg)](https://games.evandervecht.nl/)

**[Step inside](https://games.evandervecht.nl/)**. The haunted house is the lobby for all these games. You ring the bell, say your name, and find a game behind every door: in the West Wing, the East Wing, the basement, upstairs and in the garden. Careful, the house is alive. It breathes, blinks and watches you.

[![The grand hall with an open staircase, two statues and a moonlit window](lobby/img/grand-hall.jpg)](https://games.evandervecht.nl/#hall)

## Games

| Game | Folder | Play directly |
|---|---|---|
| Can We Fix This? | `can-we-fix-this` | [Start](https://games.evandervecht.nl/can-we-fix-this/) |
| Is It Dead Yet? | `is-it-dead-yet` | [Start](https://games.evandervecht.nl/is-it-dead-yet/) |
| The Family Portraits | `the-family-portraits` | [Start](https://games.evandervecht.nl/the-family-portraits/) |
| Dinner with Count Vesper | `dinner-with-count-vesper` | [Start](https://games.evandervecht.nl/dinner-with-count-vesper/) |
| The Clockmaker | `the-clockmaker` | [Start](https://games.evandervecht.nl/the-clockmaker/) |
| The Night Porter (upstairs, left wing) | `the-night-porter` | [Start](https://games.evandervecht.nl/the-night-porter/) |
| The Count's Chess (upstairs, left wing) | `the-counts-chess` | [Start](https://games.evandervecht.nl/the-counts-chess/) |
| The Doll's House (upstairs, left wing) | `the-dolls-house` | [Start](https://games.evandervecht.nl/the-dolls-house/) |
| The Last Séance (upstairs, right wing) | `the-last-seance` | [Start](https://games.evandervecht.nl/the-last-seance/) |
| The Organ (upstairs, right wing) | `the-organ` | [Start](https://games.evandervecht.nl/the-organ/) |
| The Crow Keeper (garden) | `the-crow-keeper` | [Start](https://games.evandervecht.nl/the-crow-keeper/) |
| The Garden Nights (garden) | `the-garden-nights` | [Start](https://games.evandervecht.nl/the-garden-nights/) |
| The Spook Ride (garden) | `the-spook-ride` | [Start](https://games.evandervecht.nl/the-spook-ride/) |
| The Endless Stairs (basement) | `the-endless-stairs` | [Start](https://games.evandervecht.nl/the-endless-stairs/) |
| The Cellar Below (basement) | `the-cellar-below` | [Start](https://games.evandervecht.nl/the-cellar-below/) |
| The Crypt (basement) | `the-crypt` | [Start](https://games.evandervecht.nl/the-crypt/) |
| The Ghost Train (basement) | `the-ghost-train` | [Start](https://games.evandervecht.nl/the-ghost-train/) |
| The East Wing (its own door) | `the-east-wing` | [Start](https://games.evandervecht.nl/the-east-wing/) |

## Lobby controls

- **Outside:** tap the house or "Ring the bell". The house asks your name and keeps your progress under it, in this browser. "Into the garden" walks you to a signpost with a board for every game out there.
- **Inside:** drag up or down, scroll, or use W/S to walk. Drag sideways or use A/D to look around.
- **Grand hall:** tap the West Wing door on the left to go in. The notice beside it lists the games. On the right are the East Wing door and, behind the pillar, the basement door. The staircase takes you to the upper floor, with a left wing and a right wing.
- **Play:** tap a door, or a name at the bottom, and choose "Play". The door opens and you see the room of the game before you walk in. "Back to the house" and your browser's back button bring you back to that same door.

## Add a game

1. Create a new folder with a unique name, in lowercase with hyphens. If the name exists, add something to tell them apart. Never overwrite an existing folder.
2. Put `index.html` directly in that folder and use relative paths only.
3. Write all text in the game in English.
4. Keep progress per player name. How that works is in [docs/player-progress.md](docs/player-progress.md).
5. Add a block to `games.json`. The door and the name on the notice appear by themselves, and the corridor grows when needed.
6. Add a row to the table above.

```json
{
  "folder": "name-of-the-folder",
  "name": "Name on the door",
  "text": "One sentence about the game.",
  "color": "#6fb7ff",
  "image": "lobby/img/name-of-the-folder.jpg"
}
```

You can leave out `image`; the first letter of the name then appears on the door. What you see when that door opens is the game's own room: add `"room"` (its width, height and depth in metres, and how far outside the door the picture is taken) and run `tools/rooms/rooms.py`, which photographs it into `lobby/img/rooms/`. Without `room` there is a dark room with one candle. Without `door`, a game appears in the West Wing. Other places:

| `door` | Where | Room for |
|---|---|---|
| `"upper-left"` | Upper floor, left wing | as many as you like |
| `"upper-right"` | Upper floor, right wing | as many as you like |
| `"garden"` | A board on the signpost in the garden | as many as you like, the post grows with them |
| `"basement"` | Basement door in the grand hall | as many as you like, you choose on the card |
| `"east"` | East Wing door in the grand hall | one |

### The same look and sound

All newer games are built on `shared/`. It holds the title and loading screen, buttons, camera, sounds and set pieces, and it uses the wood, wallpaper, candles and portraits of the house itself. A new game then needs three files: `index.html`, `game.js` and `rules.js`. Copy `the-family-portraits/` for a short example. These games take their version from `version.txt`, so raise that number after a change.

### More nights in the garden

The Garden Nights is made to grow. Each night is one area, and the menu, unlocking and saving follow by themselves. For a new one:

1. Add a block to `AREAS` in `the-garden-nights/rules.js`: name, size, which enemies come at what time, and the bosses. A new night at the end of the list opens when you survive the one before it.
2. Add a layout with the same `id` to `LAYOUT`, and trees, graves or lanterns to scatter around to `FILL`, both in the same file.
3. Add the light, mist and ground for that `id` to `LOOK` in `the-garden-nights/stage.js`.

Weapons, spells, upgrades, gear (`ITEMS`), characters (`HEROES`) and their powers (`POWERS`) are lists at the top of `rules.js`. That file draws nothing, so a script can play it thousands of times to check whether a night is still fair. You wear two rings and one of everything else; that rule is `SLOTS` and `slotFor`.

Everybody in the garden is a small file in `the-garden-nights/cast/`, and `tools/cast/make.sh` builds them. The heroes are in `heroes.py`, the enemies and bosses in `foes.py`. People start as a human body from [MakeHuman](https://github.com/makehumancommunity/makehuman) (its bodies are CC0, free for any use) and get clothes, hair, hats and tools; the wolf, the bat and the crow are modelled from scratch. How they walk, strike and fall is in `shared/people.js`, a short function per movement. A new enemy needs a figure in `foes.py`, a line in `CAST` (people.js) and a line in `FOES` (rules.js). How they move is in `shared/people.js` and `shared/gait.js`: a foot stands still on the ground while it carries weight, and knees and hips follow from that, so nobody slides. Every walker has its steps worked out for eight speeds, and the game picks the one that fits; a wolf walks, trots or gallops.

Players can change the picture themselves by the fire, under "More": brightness, contrast, colour, warmth, mist and shaking. The defaults are in `PICTURE` in `game.js`, and the colours of each night in `LOOK` in `stage.js`.

### Your own hand and feet

In The Endless Stairs you see yourself: a right hand with a candlestick, and two legs that test a step, go first and follow. `tools/hand/make.sh` makes them: `hand.py` puts a hand from [MakeHuman](https://github.com/makehumancommunity/makehuman) (CC0, free for any use) around the ring of the candlestick, paints the skin and dresses the arm; `leg.py` models a boot and a trouser leg. `the-endless-stairs/js/body.js` puts them in the game: the candle burns down with the bar on the screen, and each trouser leg bends over ankle, knee and hip.

### The Cellar Below

A first-person puzzle with two linked portals. The first two of five rooms are ready: the wine cellar and the coal room. Each room is one address, `the-cellar-below/?room=coal`; without it you go on where you were.

- `world.js` holds every rule: walls, portals, falling, carrying, plates and gates. It draws nothing, so a robot can play it. Everything is a box, and a portal is a real hole in the wall: you, and whatever you carry, are half on one side and half on the other while you step through.
- `rooms.js` holds the rooms as the rules see them. You start with solid rock and `cut` rooms out of it; `moon` is a slab of pale stone where portals hold, and `heap` is a heap of coal that you can climb. `things`, `plates`, `gates`, `marks` (where you come back after a fall) and `tips` (for somebody who is stuck) are lists.
- `portals.js` draws the live view through each portal, from the place where your eye would be on the other side, up to three portals deep.
- `look.js` puts the surfaces on everything, and makes the water, the moonlight and the lantern in your hand. `game.js` does the walking, looking, sounds and buttons.

What you see is made beforehand by `tools/cellar/make.sh`, all from code. `stone.py` makes the surfaces in metres: rubble walls, brick, flagstones, dressed stone, oak, iron, moonstone and coal. `room.py` reads the blocks from `rooms.js` and builds the cellar around them: walls that really bulge where a stone sticks out, vaults, arches, a timber ceiling, casks, racks, crates and candles, and for the coal room heaps of loose coal, a chute, a wagon on rails, pipes and a fire. `rock.py` then works out the light of all candles and what bounces back from the walls, once, for every point; that is why a phone can show a room full of candles. Only your lantern, the portals and the two beams of moonlight are live. `lamp.py` closes a hand from `tools/hand` around the handle of the lantern. A new room needs a function in `rooms.js`, a line in `ROOMS` and a function with the same name in `room.py`. `see` in `rooms.js` says which parts of a room can be seen from where, so that a phone never draws what is behind a wall.

### The Crypt

A falling-block puzzle with coffins, bones and gravestones. `rules.js` holds every rule and draws nothing, so a robot can play it: which things come down (`KIND`, as squares that hang together), how often (`HAT`), how fast (`pace`), what counts as a whole skeleton (`WHOLE`) and how long a restless coffin waits (`WAIT`). When a row is full, whatever sticks out of it breaks into loose squares, and everything that hangs in the air comes down. That can fill the next row.

- `stage.js` moves everything: the ropes, the falls, the dust, the souls, and the lid of somebody who was not asleep. It follows what the rules report, one event at a time (`play` in `game.js`).
- When a level is over (`LEVEL` rows), a bell tolls, the candles go out one by one, the floor of the grave slides open and the lowest rows sink away (`SINK` in `rules.js`, `sink` in `stage.js`). Then the candles burn again in the colour of the next level (`TONE`).
- `scare.js` has the four who may come at you in that dark: a hand, a wolf, a dead woman and the Count. Each of them is eight pictures on one sheet (`scare/`), and `ACT` says when which picture shows, how large, and with which sound. Nobody comes after the first level, and never twice in a row (`somebody` in `game.js`). There is a switch for them on the first page and in the pause menu, and whoever has asked their device for less movement never sees them.
- `look.js` puts up the wall and gives every thing its surface. `shared/stone.js` holds the masonry that this game shares with The Cellar Below.
- `sounds.js` plays the sounds, lets the man with the ropes speak (`SAY`), and plays a waltz live on real instruments, so that it can hurry along with the level. The tune is a list of notes (`SCORE`), the instruments are in `shared/band/`.

`tools/crypt/make.sh` makes what you see and hear. `pieces.py` sculpts every thing in clay, up to the knots on the cross. `bake.py` takes its portrait straight from the front, with grain, cracks and moss, and makes a light model that carries it. A new thing needs a function in `pieces.py`, a place in `PLACE` (`bake.py`), a line in `KIND` and a line in `HAT`. `ossuary.py` stacks the wall of skulls and thigh bones, and `wall.py` builds the arches, niches and candles. The sounds come from `tools/sound/crypt.py`.

`tools/scare/` films the four who scare you, in the same studio as the family portraits (Blender, Cycles): real skin, fur hair by hair, and a camera that moves while the picture is taken. `hand.py`, `wolf.py`, `dead.py` and `count.py` build them, `shoot.py <name>` takes the eight pictures (about one minute each), and `shoot.py pack` puts them on their sheets.

### The Spook Ride

A fairground ride on rails with a cork pistol. `rules.js` holds the whole ride and draws nothing, so a robot can take a seat: where the rails go (`TRACK`, straight pieces and bends), how fast the cart runs (`SPEED`), where it stands still (`STOPS`), who waits where and how they move (`guests`), what they are worth (`KIND`) and what you are called at the end (`RANKS`). A new guest is one line in `guests`: who, after how many metres, for how long, and a small function that says where they are. On a phone you see little of what is beside you, so your head turns towards whoever shows up, one at a time; that is `glance`.

- `stage.js` gives everybody a body. People and animals come from `the-garden-nights/cast/`, the graves from The Crypt (`shared/things.js`), and for the last few seconds the Count comes over from his own chess table, face and all. He takes your picture too (`photo`).
- `look.js` puts up what stands still. Only the part that you ride through is drawn. Behind every mirror stands the same gallery once more, the other way round, with you in it.
- `sounds.js` has the wheels, the guests, the man with the loudspeaker (`SAY`) and one waltz in three dresses (`STOPS`): a fairground organ, a music box and a church organ. `shared/tune.js` plays it live; The Crypt uses it as well.

`tools/ride/make.sh` makes what you see and hear. `ride.py` reads the rails from `rules.js` and builds everything around them, scene by scene, with the light of every candle and bulb. `fist.py` closes a hand from `tools/hand` around the pistol (`shared/near.js` lights it, and the hand with the lantern in The Cellar Below). `sound.py` works out every squeak and roar.

### The Ghost Train

A race against the clock through a tunnel, with a train behind you. `rules.js` holds the whole run and draws nothing, so a robot can ride it. Every kind of tunnel is one line in `PIECE` (how long it is, how far it bends, how steep it is), and the way out is a few lines of text (`WAY`): one piece after the other, and behind each slash what hangs there. `b` is a beam, `l` and `r` are doors on that side, `c` hangs in the middle, `a` is the axe, `x` is a swarm of bats, and `o ( ) _` are souls that push you along. So a new tunnel is a new line of text. The trains (`TRAINS`) each have a time; beat it and the next one comes after you.

- `look.js` lays the tunnel while you ride. Every piece exists once, with its light in it, and is used again and again. Both ways behind a fork are already there before you choose.
- `stage.js` has the wagon, your hands, everything that hangs in the way, the ghost of your own best ride and the train. At speed the edges of the picture streak by (`G.rush` in `shared/shell.js`).
- `game.js` keeps your record: where you were every fifth of a second, how far you leaned and whether you ducked. The best score counts down from ten minutes, so that higher is better here too; `clock` in `games.json` tells the lobby to show it as a time.
- `sounds.js` has the wheels, the wind, the lady of the railway (`SAY`), and a gallop that gets more instruments with every train.

`tools/train/make.sh` makes what you see and hear. `train.py` reads the pieces from `rules.js` and builds them side by side, each with the light of its own candles. `things.py` makes the wagon, the obstacles and the train with its skull, `bar.py` closes both your hands around the bar, and `sound.py` works out the rest.

### The Organ

A church organ that you play in time with the music, with somebody asleep behind you. `rules.js` holds the music and every rule, and draws nothing, so a robot can play it. A piece (`PIECES`) is three lines of text: `top` is the melody, which is yours, `low` and `mid` are the pedals and the other hand, which the organ plays by itself. `A4:1.5` is a note and how many beats it lasts, `R` is a rest, and the bar lines are only there to check the sum. All of it is old enough to belong to everybody. `chart` decides which notes come down to your four keys: the heavy beats first, and as many others as your hands can manage (`HANDS`: a pupil gets fewer notes of the very same piece). High notes lie to the right, low notes to the left. So a new piece is a new block of text, with a line in `STOPS` (`sounds.js`) for what it sounds like.

- `Play` judges you: 55 thousandths of a second off is perfect, 110 is good, 160 is just in time (`WITHIN`). Missed notes and wrong keys wake the sleeper up, right ones let them doze off again. Three candles are 55%, 82% and 95% well played (`STARS`).
- `sounds.js` makes every pipe live, because the note has to sound the moment you press. An organist pulls stops, and so does `STOPS`: kinds of pipe (`PIPE`), an octave higher or lower, and for the Mountain King more and more of them as it goes on. The music runs on the clock of the sound, and `music.time` tells when you really hear it. Headphones without a wire are late; under "Pause" you can move the souls along.
- `guest.js` is whoever sleeps there: how they breathe, turn over, sit up, stand, come closer, and go back to bed. They come from `the-garden-nights/cast/`.
- `look.js` puts up the organ and the hall. The mirror is no reflection: behind the frame stands a second room, tilted forward, and only what the frame shows is drawn. The candles in there can go out, from the far end to the front.

`tools/organ/make.sh` makes what you see and hear. `organ.py` builds the organ, the keys and the hall with the light of every candle, `sound.py` works out the wind, the footsteps and the bellows, and `tools/voice.py organ` lets the butler whisper and everybody snore.

### The Doll's House

A small puzzle in a room full of dolls. A note says how the doll's house has to be furnished, and as long as you look at the house, the dolls in the nursery come closer behind your back. Look at somebody for a second (`STARE`) and they give up, for a while (`REST`). Look away too soon and they only stand still for that moment. In the attic stands the nursery once more, very small: there you see where everybody is, until somebody puts out the light.

- `rules.js` knows everything and draws nothing, so a robot can play it. Six rooms, nine things (`ITEMS`), and rules such as "directly above", "on different sides" and "higher than" (`RULE`). `puzzle` picks a house first, and then adds rules until only that one house is left, so there is always exactly one answer. `HOUSES` has the ten nights: how many things, which dolls and how long they need for the way to you. After that there is a new house every night. `DOLLS` says from which side everybody comes and how fast. Later on somebody moves your furniture (`move`), or the light in the attic goes out (`dark`).
- `guest.js` has every doll in seven poses, one for every step. Nobody ever sees them move, so there is no walking: only the eyes, the eyelids and the head follow you. The bear has fur, drawn in eight thin layers on top of each other.
- `stage.js` is the furniture, the dolls and their small twins in the attic, and where you look. `look.js` lights everybody with the same three candles that the room was lit with beforehand, and lets them throw a shadow.
- `sounds.js` puts every sound on the side where it comes from. With headphones you know who is coming. The music box slows down when somebody is very close, strings come up under it, and whoever stands right behind you breathes. Every sound is a real recording, and there are several of each ([where they come from](docs/sounds.md)).

`tools/dolls/make.sh` makes what you see and hear. `faces.py` makes porcelain heads from real proportions, with eyes of glass, and breaks one of them; `cast.py` gives them a body (`body.py`) and dresses them; `things.py` is the furniture; `nursery.py` builds the nursery, the doll's house and the small nursery, with the light of every candle and the moon. `tools/sound/dolls.py` cuts and mixes the sounds from real recordings, and `tools/sound/say.py child` lets the child speak.

### The Count's Chess

`rules.js` holds the classic rules and `house.js` the house rules. Neither draws anything, so scripts can play them against each other. The hearts, blows and powers of the pieces are short lists at the top of `house.js`; how strong each opponent plays is in `RIVALS` (classic) and `LEVELS` (house rules).

Across the table sits whoever you choose: the Count, the butler or the maid, and nobody when you play with a friend. They pick up their own pieces with their own hands (`take`, `bring` and `drop` in `game.js`; how a hand closes around a piece is `GRIP` in `count.js`), and they have their own voices and lines (`SAY` in `ui.js`). When a piece is taken, each of them takes it in their own way, a pawn lightly and a queen hard: that is the list `WAY` in `feelings.js`. What their hands can do besides moving pieces (a hand to the mouth, a wagging finger, a fist on the table) is `POSE` in `count.js`: where the wrist goes, where the fingers point and where the palm looks. Each of them is one file, `count.bin`, `butler.bin` or `maid.bin`, with pictures of the skin. `tools/count/make.sh` builds all three: a human body from [MakeHuman](https://github.com/makehumancommunity/makehuman) (its bodies are CC0, free for any use) gets a face, sits down at the table, is dressed, painted, combed and packed. The Count's coat and cape fall into their folds in Blender. A face is a list of numbers, in `tools/count/shape.py` for the Count and in `tools/count/guests.py` for the other two; their moods are the lists `MOOD` and `WHO` in `the-counts-chess/count.js`.

## The family portraits

The five pictures in `lobby/img/family/` hang in the wings, in The Family Portraits, at Dinner with Count Vesper, on The Endless Stairs and in The East Wing. `tools/family/make.sh` paints them: everybody sits for the painter as a 3D person in Blender, hair by hair and with real cloth, and the photograph that comes out is turned into an old oil painting with brush strokes, varnish and hairline cracks. The Count is the very same man who plays chess. `shared/family.js` hangs them on a wall and keeps the eyes alive: they follow you, blink and glow. `eyes.jpg` holds the same faces with their eyes shut.

## The voice of the house

The lines at the front door are recordings in `lobby/voice/`. `tools/voice.py` makes them: an open speech model (Kokoro, Apache 2.0) says the words, and the script turns that into a monster. There are three voices, `ghost` (in use now), `beast` and `count`, and new lines go in the list `LINES`. What the Count, the butler and the maid say at the chess board comes from the same script (`CHESS`, `BUTLER` and `MAID`), and so do the man with the loudspeaker at The Spook Ride (`SHOWMAN`), the lady of the railway (`STATION`) and the butler beside The Organ (`HUSH`). The newest voices sound like real people, because nothing is done to them afterwards: the child in The Doll's House and the man with the ropes in The Crypt come from `tools/sound/say.py`. Everything without words comes from it too: `tools/voice.py throat` shapes air the way a throat does, for the laugh of the Count, a polite cough, a gasp, a sigh, and for whoever coughs in the pipes of The Cellar Below. The front of the house moves with the sound: the porch is its mouth, the lit windows are its eyes.

## Change the lobby

After a change in `lobby/` or `shared/`, raise the version number in both `index.html` and `version.txt`. Visitors then never get a mix of old and new files. Adding a game to `games.json` does not need this.

## Run it locally

Start `python3 -m http.server 8000` in this folder and open `http://localhost:8000`. Double-clicking `index.html` does not work. There is no build step.
