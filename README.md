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
  <img alt="Web Audio, no sound files" src="https://img.shields.io/badge/Web%20Audio-no%20sound%20files-009688.svg?style=for-the-badge">
</p>

[![A haunted house with lit windows in front of a huge full moon](lobby/img/spookhuis.jpg)](https://games.evandervecht.nl/)

**[Step inside](https://games.evandervecht.nl/)**. The haunted house is the lobby for all these games. You enter the grand hall, go through the West Wing door, and find a game behind every door in that corridor. Careful, the house is alive. It breathes, blinks and watches you.

[![The grand hall with a closed staircase, two statues and a moonlit window](lobby/img/grand-hall.jpg)](https://games.evandervecht.nl/#hall)

## Games

| Game | Folder | Play directly |
|---|---|---|
| Can We Fix This? | `can-we-fix-this` | [Start](https://games.evandervecht.nl/can-we-fix-this/) |
| Is It Dead Yet? | `is-it-dead-yet` | [Start](https://games.evandervecht.nl/is-it-dead-yet/) |
| The Endless Stairs (basement) | `the-endless-stairs` | [Start](https://games.evandervecht.nl/the-endless-stairs/) |
| The East Wing (its own door) | `the-east-wing` | [Start](https://games.evandervecht.nl/the-east-wing/) |

## Lobby controls

- **Outside:** tap the house or "Step inside".
- **Inside:** drag up or down, scroll, or use W/S to walk. Drag sideways or use A/D to look around.
- **Grand hall:** tap the West Wing door on the left to go in. The notice beside it lists the games. On the right are the East Wing door and, behind the pillar, the basement door. The staircase is closed for now.
- **Play:** tap a door, or a name at the bottom, and choose "Play". Your browser's back button returns you to the West Wing.

## Add a game

1. Create a new folder with a unique name, in lowercase with hyphens. If the name exists, add something to tell them apart. Never overwrite an existing folder.
2. Put `index.html` directly in that folder and use relative paths only.
3. Write all text in the game in English.
4. For saved scores, use a key that contains the folder name: all games share one web address.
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

You can leave out `image`; the first letter of the name then appears on the door. Games appear in the West Wing, unless they have `"door": "basement"` or `"door": "east"`. Those doors in the grand hall hold one game each.

## Change the lobby

After a change in `lobby/`, raise the version number in both `index.html` and `version.txt`. Visitors then never get a mix of old and new files. Adding a game to `games.json` does not need this.

## Run it locally

Start `python3 -m http.server 8000` in this folder and open `http://localhost:8000`. Double-clicking `index.html` does not work. There is no build step.
