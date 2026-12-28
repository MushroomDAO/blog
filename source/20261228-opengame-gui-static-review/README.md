<div align="center">

<a href="https://opengame.io/gui"><img src="assets/banner.jpg" alt="A wall of game interface screens from the OpenGame Game UI Database" width="100%"></a>

# OpenGame Game UI Database

**15,112 game interface screens in 1,574 complete sets, each with a gameplay clip. Free for people and coding agents.**

[Browse the database](https://opengame.io/gui) · [Connect an agent](#give-it-to-your-coding-agent) · [CLI](#from-a-terminal) · [API](#api) · [Catalogue](docs/catalogue.md) · [Licence](LICENSE.md)

![Screens](https://img.shields.io/badge/screens-15%2C112-0054FF?style=flat-square)
![Sets](https://img.shields.io/badge/complete%20sets-1%2C574-0A0A0A?style=flat-square)
![MCP](https://img.shields.io/badge/MCP-remote%20HTTP%2C%20no%20key-0A0A0A?style=flat-square)
![Licence](https://img.shields.io/badge/licence-free%20to%20use-0A0A0A?style=flat-square)

</div>

Every set is one game's whole interface: title screen, main menu, HUD, inventory, map, settings, results and more, drawn at 1920 × 1080 in one style, and a six-second gameplay clip of one of its screens in motion. Search by the game that inspired a set, by what a screen is, or by how it is drawn.

## Give it to your coding agent

Paste this to the agent you already use:

```text
Add the OpenGame Game UI Database as an MCP server named "opengame-gui".
It is a remote HTTP server at https://gui.opengame.io/mcp and needs no API key. Add it to
your own MCP settings, then use it to find reference screens by game, screen type or art
style whenever we design game UI.
```

Or add it yourself:

| Agent | How |
|---|---|
| Claude Code | `claude mcp add --transport http opengame-gui https://gui.opengame.io/mcp` |
| Gemini CLI | `gemini mcp add --transport http opengame-gui https://gui.opengame.io/mcp` |
| Cursor | `.cursor/mcp.json`: `{ "mcpServers": { "opengame-gui": { "url": "https://gui.opengame.io/mcp" } } }` |
| Codex | `~/.codex/config.toml`: `[mcp_servers.opengame-gui]` then `url = "https://gui.opengame.io/mcp"` |
| VS Code | `.vscode/mcp.json`: `{ "servers": { "opengame-gui": { "type": "http", "url": "https://gui.opengame.io/mcp" } } }` |

No account and no key.

### What the agent can do

| Tool | What it answers |
|---|---|
| `search_screens` | Screens by game, by words in a label, by screen type, art style, genre, platform, era or point of view |
| `search_sets` | Whole sets, for a full reference in one style |
| `get_set` | Every screen of one set, in order |
| `get_screen` | One screen's details and the picture itself, so the agent can look at it |
| `get_gameplay_video` | One set's gameplay clip: the 1080p, 720p and preview files and a poster |
| `get_my_library` | The sets and screens you saved on opengame.io/gui, with your OpenGame token |
| `list_types` | Every value the filters take, with how many screens each type has |

Every result carries the picture's address at 1920, 960 and 480 pixels wide and the page a person can open. A filter value the server does not know comes back with what it most likely meant, so the agent can ask again.

## From a terminal

The OpenGame CLI reads the same database, with no sign-in:

```sh
npx @opengamehq/cli gui search inventory --style pixel-art
npx @opengamehq/cli gui sets zelda
npx @opengamehq/cli gui get harbor-dash --out refs --video
```

`gui types` lists every filter value, `gui videos` lists sets with their clips, and `gui library` lists what you saved on opengame.io/gui after `opengame login`. Every list ends with the command for its next page.

## API

Open, read-only, no key. Everything is JSON from `https://gui.opengame.io`.

```sh
# Inventory screens inspired by a Zelda game
curl "https://gui.opengame.io/v1/search?q=zelda&type=inventory"

# Pixel art sets from the 1990s
curl "https://gui.opengame.io/v1/sets?style=pixel-art&era=1990s"

# One set, every screen
curl "https://gui.opengame.io/v1/sets/harbor-dash"

# Every filter value, with counts
curl "https://gui.opengame.io/v1/types"
```

| Endpoint | Returns |
|---|---|
| `GET /v1/search` | Screens. Filters: `q`, `type`, `category`, `style`, `genre`, `platform`, `era`, `view`; `limit` and `offset` to page |
| `GET /v1/sets` | Sets, by the same filters |
| `GET /v1/sets/{set}` | One set and every screen in it |
| `GET /v1/sets/{set}/{screen}` | One screen |
| `GET /v1/videos` | Sets with their gameplay clips, by the same filters |
| `GET /v1/types` | Categories, screen types, styles, genres, platforms, eras and points of view |
| `GET /v1/library` | The sets and screens you saved on opengame.io/gui. Send an OpenGame token with read scope as `Authorization: Bearer`; make one at [opengame.io/settings/tokens](https://opengame.io/settings/tokens) or run `opengame login` |
| `GET /catalogue.json` | The whole database in one file, about 0.7 MB compressed |

A filter takes several values separated by commas (`type=hud,inventory`), in any case, by key or label. A value or parameter the API does not use is named back in `not_understood`, with `did_you_mean` and a `hint`, so a typo never reads as "everything". There is a rate limit of 300 requests a minute per address.

## Fetch the pictures

Every picture is a plain file, cached at the edge.

| File | Address |
|---|---|
| A screen, full size | `/i/<set>/<screen>.<hash>.1920.webp` |
| A screen, half size | `/i/<set>/<screen>.<hash>.960.webp` |
| A screen, card size | `/i/<set>/<screen>.<hash>.480.webp` |
| Every screen of a set in one strip | `/i/<set>/strip.<hash>.160.webp` |
| A set's gameplay clip, 1080p with sound | `/v/<set>/<hash>.1080.mp4` |
| The same clip at 720p | `/v/<set>/<hash>.720.mp4` |
| A small silent preview | `/v/<set>/<hash>.480.mp4` |
| The clip's first frame | `/v/<set>/<hash>.poster.webp` |

Add `?download=1` to have a file arrive as a named attachment. The hash is part of the name, so an address never changes what it shows and can be cached for good. [`docs/catalogue.md`](docs/catalogue.md) describes every field.

```sh
# Every full-size inventory screen inspired by a Zelda game, as addresses
curl -s "https://gui.opengame.io/v1/search?q=zelda&type=inventory&limit=100" | jq -r '.results[].image'
```

## What is in it

| | |
|---|---|
| Sets | 1,574, each with 5 to 15 screens |
| Screens | 15,112, all 1920 × 1080 WebP |
| Gameplay clips | 1,574, one a set, six seconds at 1920 × 1080 with sound |
| Screen types | 29, in 8 categories |
| Art styles | 10 |
| Genres | 10 |
| Platform families | 7 |

### Screen types

A screen has exactly one type, and a type belongs to exactly one category.

| Category | Types |
|---|---|
| Start | Title screen · Main menu · Save and load · Loading |
| In play | Gameplay · HUD · Dialogue · Pause |
| Setup | Mode and level select · Character and team select · Lobby · Briefing and rules |
| Gear | Loadout · Inventory · Garage and hangar · Shop and crafting · Customization |
| Growth | Skills and abilities · Party and roster · Progression |
| World | Maps · Quests and objectives · Journal and codex |
| Outcome | Results · Leaderboards and records · Replay and photo |
| System | Settings · Tutorial and training · Editors and management |

The machine-readable list is [`data/taxonomy.json`](data/taxonomy.json), and [`data/catalogue.json`](data/catalogue.json) is a copy of the catalogue as of this commit.

## Licence

Free to use: reference, mood boards, prompts for image and code models, slides, videos, shipped products. You may not sell the pictures themselves or repackage them as a stock library, asset pack or dataset for sale. The full terms are in [`LICENSE.md`](LICENSE.md).

Every screen here is an original picture made for this database with Nano Banana 2, and every gameplay clip is AI generated footage made with Veo 3.1 Fast in the style of its set, not footage of any released game. The clips are free to use on the same terms as the pictures. Each set is an original concept with its own title, and names the released game that inspired its look so that you can find it. All rights in the games named here, and in their art, names, characters and trademarks, belong to their respective owners; OpenGame is not affiliated with or endorsed by any of them. See [`NOTICE.md`](NOTICE.md).

## Related

**[OpenGame Game Character Database](https://github.com/opengamehq/game-character-database)**: 2,375 original 3D characters, rigged and animated, as GLB and FBX, free to use in your own games. Pick your screens here and the heroes to go with them there. Browse it at [opengame.io/gcd](https://opengame.io/gcd), or give your agent `https://characters.opengame.io/mcp`.

## About this repository

This repository documents the database and holds its catalogue. It does not take issues or pull requests. The gallery lives at [opengame.io/gui](https://opengame.io/gui).

<p align="center"><sub>This is a free tool for humans and agents with all original game inspirations credited. If you own a game and still want it removed, email us at <a href="mailto:team@opengame.io">team@opengame.io</a> and we'll act on it promptly.</sub></p>
