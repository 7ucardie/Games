# Player progress: now and later

This is the design for keeping a player's progress. Parts 1 and 2 are built. Part 3 is a plan.

## 1. Now: in the browser

You ring the bell, the house asks your name, and everything you do is kept under that name in this browser.

```json
{
  "v": 1,
  "player": "Mia",
  "players": {
    "Mia": { "since": "2026-12-31", "plays": 12, "best": { "the-night-porter": 4, "the-clockmaker": 9 },
      "save": { "the-garden-nights": { "stubs": 31, "up": { "coat": 2 }, "won": ["garden"], "best": { "garden": 421 } } } }
  }
}
```

The browser entry is called `haunted-house`. Rules for every game:

- `best` holds one whole number per game folder. Higher is better.
- A race against the clock counts down: `best` is `clock` (in `games.json`, in thousandths of a second) minus the time. The lobby turns it back into a time.
- `unit` in `games.json` says what is counted, one and more than one: `["candle", "candles"]` for The Organ, `["button", "buttons"]` for The Doll's House. Without it the lobby shows just the number.
- A list holds at most 200 things when it travels to another device. Longer ones go in boxes: The Ghost Train keeps its record as lists of 100 numbers.
- `save` holds whatever else a game wants to remember for this player, one block per game folder. The Garden Nights keeps its candle stubs, bought tools, open nights, gear, chosen character and picture settings there.
- A saved game that is still going on gets its own entry: `<folder>-save@<name>`. Without a name it is `<folder>-save`.
- Games in `shared/` get this for free through `save` in `shared/shell.js`.
- Somebody who starts a game without ringing the bell plays as `Guest`. The first new name takes over what the guest did.

What this can't do:

- It stays on one device and in one browser.
- A name is not a password. Anybody on the same device can play as Mia.
- Safari erases what a site saved after seven days of using Safari without visiting that site. A site that was added to the home screen does not have this problem.

## 2. Take it with you, without a server

By the fire in The Garden Nights, under "More", one player's progress in all games goes into a file (`haunted-house-mia.json`) or into a piece of text to copy. On the other device you load the file or paste the text. The game shows whose save it is and asks before it replaces what that browser knew about that player. Nothing is merged yet. This needs no server and no account, and it protects against Safari.

The code is in `shared/progress.js`, so other games and the lobby can use it too. What comes in is checked: only numbers, words, lists and boxes, and nothing too big.

## 3. Online

GitHub Pages can only serve files, so the online part needs a small service with a database next to it.

### Tables

| Table | Columns |
|---|---|
| `players` | `id`, `name`, `key_hash`, `created_at` |
| `progress` | `player_id`, `game`, `best`, `save` (JSON), `updated_at`; one row per player and game |
| `coins` | `id`, `player_id`, `game`, `amount`, `at`; one row per time you earn or spend |

### Calls

| Call | What it does |
|---|---|
| `POST /v1/players` | Name in, player and secret house key out |
| `GET /v1/progress` | Everything of this player |
| `PUT /v1/progress` | Send changes, get the merged result back |
| `DELETE /v1/players/me` | Erase this player completely |

### Who are you?

- The browser keeps a long random house key. The server only stores a hash of it.
- The player sees the key once as four words and can write them down. Those words bring the progress to another device.
- No email address and no password. If somebody loses the words, the progress on that device is all that is left.

### When two devices disagree

- `best`: the highest number wins.
- `save`: the newest one wins, per game.
- `coins`: never store a total. Store every gain and expense with its own `id` and add them up. Two devices then can't erase each other's coins.
- No connection: keep playing, send later.

### Privacy

Names can be names of children. Ask for a nickname, store nothing else about the person, and keep the button that erases everything.

### Cheating

A browser can send any score it likes. For friends and family that is fine. For a public ranking the server has to replay the run: every game in `shared/` keeps its rules in `rules.js`, without any drawing, so a server can run the same rules on the same moves.

## 4. One reward for the whole house

Proposal, not built: every game pays out **candle stubs**, for the first time you reach a goal and a few for every run. You spend them in the house, not to win: a different lantern, a name plate on your own door, a portrait of yourself in the West Wing. The house level is the number of goals you reached in all games together.
