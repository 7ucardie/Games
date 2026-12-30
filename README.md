# The Haunted House

[![A haunted house with lit windows in front of a huge full moon](lobby/img/spookhuis.jpg)](https://7ucardie.github.io/Games/)

**[Step inside](https://7ucardie.github.io/Games/)**. The haunted house is the lobby for all these games. You enter the grand hall, go through the West Wing door, and find a game behind every door in that corridor. Careful, the house is alive. It breathes, blinks and watches you.

[![The grand hall with a closed staircase, two statues and a moonlit window](lobby/img/grand-hall.jpg)](https://7ucardie.github.io/Games/#hall)

## Games

| Game | Folder | Play directly |
|---|---|---|
| Can We Fix This? | `can-we-fix-this` | [Start](https://7ucardie.github.io/Games/can-we-fix-this/) |
| Is It Dead Yet? | `is-it-dead-yet` | [Start](https://7ucardie.github.io/Games/is-it-dead-yet/) |

## Lobby controls

- **Outside:** tap the house or "Step inside".
- **Inside:** drag up or down, scroll, or use W/S to walk. Drag sideways or use A/D to look around.
- **Grand hall:** tap the West Wing door on the left to go in. The notice beside it lists the games. The staircase and the East Wing are closed for now.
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

You can leave out `image`; the first letter of the name then appears on the door.

## Change the lobby

After a change in `lobby/`, raise the version number in both `index.html` and `version.txt`. Visitors then never get a mix of old and new files. Adding a game to `games.json` does not need this.

## Run it locally

Start `python3 -m http.server 8000` in this folder and open `http://localhost:8000`. Double-clicking `index.html` does not work. There is no build step.
