# Expeditions

Lead a party of adventurers in single file out into the wilderness. The party is your
health: every boulder, wolf and goblin thief it runs into costs the adventurer at the
back, and every ration it picks up recruits another. The wilderness has no edge, and
each ring further from camp is harder and worth more: how far out can you get? Keys open
the gates of landmarks and the chests inside, tonics and shields help for a few seconds,
and each expedition raises the party's level, which makes it stronger. Classic, the
snake game it grew from, is a mode beside it.

Free, offline and private: no accounts, servers or tracking. For Windows, Linux and
Android. It's also a game in [Number Go Up](https://github.com/MrJimmmySmitts/number-go-up),
which imports it. The design: [docs/design.md](docs/design.md).

## Play

- **Desktop:** download the zip (Windows) or tar.gz (Linux) from the
  [releases](https://github.com/MrJimmmySmitts/expeditions/releases), unpack it anywhere,
  and run `Expeditions`. Or, with Python 3.11+,
  `python -m pip install -r requirements/app.txt -e .` then `python -m expeditions`
  (`--light` for the light theme).
- **Android:** install the APK from the releases (allow installing from your browser
  or files app when asked).

The arrow keys (or WASD) lead the party; after a bump, turn away, or keep going to bash
what's in the way. Space pauses; Esc quits. On the phone, tap the arrows under the field.

Your progress is kept in `save.json`: `%APPDATA%\Expeditions` on Windows,
`~/.local/share/expeditions` on Linux, the app's own storage on Android.

## Work on it

The tasks are in `Taskfile.yml` ([taskfile.dev](https://taskfile.dev)): `task --list`.

| When | Task |
| --- | --- |
| Once | `task setup` (the game editable, the libraries at their tag, the tools) |
| Changing a library too | `task setup:kits` (alloworld-kits beside this repository, editable) |
| While working | `task fix`, `task test -- -k name`, `task preview` (a throwaway save), `task phone` (the phone's screen in a window) |
| Changing code that should change nothing in play | `task record` before, `task record:check` after: 129 scenes, and which play or look different (`tools/scenes.py`) |
| After changing the controls, or adding an enemy | `task design` (AlloEngine renews its parts of [docs/design.md](docs/design.md); the rest is written by hand, in the same nine sections) |
| Before every commit | `task check` |
| Builds | `task build:desktop`, `task build:android` (on Windows, an administrator's PowerShell) |

### Layout of the `expeditions` package

| Module | What's in it |
| --- | --- |
| `classic` | Classic: the snake game, as a party on a walled field (no toolkit, like everything but the apps) |
| `wild/` | Explore, the open wilderness: `things` (the cast), `pickups` (their effects on AlloEngine's Effects), `enemies` (how each walks, on AlloEngine's Behaviour), `maps`, `landmarks`, `chunks` (made by ring), `world` (the chunks found), `view`, `march` (the party's rules) and `expedition` (the game) |
| `stats`, `party`, `outfit` | What a level gives the party (Might, Armour, Reflex, Renown, Stealth), who sets out, and the colours it's drawn in |
| `modes`, `progress` | Explore and Classic, and `make()`; experience from rings and chests, and levels |
| `palette` | The light and dark themes |
| `drawing/` | Drawn through sketchkit's `Sketch`: `wild` (Explore, in view), `classic`, `look` (the colours and the adventurers) |
| `save`, `ledger` | The save file (checked as it's read), and noting a finished game in it |
| `words` | What's said: a finished expedition, the party's level, the records |
| `spec`, `keeper` | The game as arcadeshell's screens show it, and the host they're given over the save |
| `embed` | Everything another app (Number Go Up) takes, in one place: the spec, the party and its outfit, the modes and `make()`, the two games and the boxes earned; never the standalone app's save, keeper or windows (`tests/test_embed.py` checks) |
| `app` | The game standing alone, as arcadeshell's `App`: its title, colours, save, level and records |
| `desktop/`, `phone/` | Opening that in arcadeshell's window (Qt) and phone screen (Flet) |

The libraries are from [alloworld-kits](https://github.com/MrJimmmySmitts/alloworld-kits),
asked for by version range in `pyproject.toml` (any release in it will do, so an app
takes a kits fix without waiting for this game) and pinned by tag in
`requirements/libs.txt`, the one tested here (v0.29.0): `arcadekit` (the game
core), `sketchkit` (drawing), `arcadeshell` (the game's screens on the desktop and
the phone, and the records popped up after a game that wins or places), `menukit` and
`settingskit` and `hudkit` (which arcadeshell's title menu needs), `savekit` (the
save: where it's kept, written whole, checked when read) and `recordkit` (the records: a
top 10 of scores in each mode).

### Releases

Bump the version in `pyproject.toml` and `mobile/pyproject.toml` (a test checks they
agree), commit, then push a tag such as `v0.2.0`: the Release workflow builds the
downloads and makes a draft release to check and publish. The APK is signed with the
upload key in the repository's Actions secrets (`ANDROID_UPLOAD_KEYSTORE_BASE64`,
`ANDROID_UPLOAD_KEY_ALIAS`, `ANDROID_UPLOAD_KEYSTORE_PASSWORD`,
`ANDROID_UPLOAD_KEY_PASSWORD`); without them it's debug-signed. A phone installs that,
but each build is signed with a different key, so it can't update one already there.

## Licence

Proprietary: © 2026 AlloWorld, all rights reserved. See [LICENSE](LICENSE) for the end-user licence.
