# The catalogue

`https://gui.opengame.io/catalogue.json` is the whole database in one file: about 2 MB, about 0.7 MB compressed. Keys are short because the gallery downloads all of it once.

```jsonc
{
  "version": 1,
  "generatedAt": "2026-12-20T15:00:00.000Z",
  "atlas": { "k": "9192b561347a06dc", "columns": 40, "width": 80, "height": 45 },
  "sets": [ /* one per set, below */ ]
}
```

## A set

| Key | Meaning | Example |
|---|---|---|
| `s` | The set's address segment | `harbor-dash` |
| `n` | Its title | `Harbor Dash` |
| `r` | The game it was inspired by | `Mario Kart 8 Deluxe` |
| `rs` | That name as an address segment | `mario-kart-8-deluxe` |
| `f` | The franchise, when one was named | `Mario Kart` |
| `a` | Art style key | `stylized-3d` |
| `g` | Genre keys | `["racing-sports"]` |
| `d` | One sentence on the look | `Glossy vibrant HD PBR arcade kart racer` |
| `y` | The inspiring game's year, or null | `2017` |
| `p` | Platform families | `["Nintendo"]` |
| `v` | Point of view | `Third person` |
| `c` | The first screen's average colour, six hex | `605e72` |
| `k` | Names the set's strip file | `c117c9110dcadbc8` |
| `m` | Its gameplay clip: `s` the screen it shows in motion, `h` names the clip's files, `d` seconds, `a` 1 when it has sound | `{"s":"anti-gravity-neon-harbor-loop-kart-drift-gameplay-hud","h":"49a068b7033e48d5","d":6,"a":1}` |
| `x` | Its screens, in order | below |

## A screen

| Key | Meaning | Example |
|---|---|---|
| `s` | The screen's address segment, unique in its set | `race-hud` |
| `t` | Screen type key | `hud` |
| `l` | What the screen was drawn as | `Race HUD` |
| `h` | Names the screen's picture files | `e3b705932cbfab8d` |

## Addresses

```text
https://gui.opengame.io/i/<set.s>/<screen.s>.<screen.h>.1920.webp
https://gui.opengame.io/i/<set.s>/<screen.s>.<screen.h>.960.webp
https://gui.opengame.io/i/<set.s>/<screen.s>.<screen.h>.480.webp
https://gui.opengame.io/i/<set.s>/strip.<set.k>.160.webp
https://gui.opengame.io/v/<set.s>/<set.m.h>.1080.mp4
https://gui.opengame.io/v/<set.s>/<set.m.h>.720.mp4
https://gui.opengame.io/v/<set.s>/<set.m.h>.480.mp4
https://gui.opengame.io/v/<set.s>/<set.m.h>.poster.webp
https://gui.opengame.io/atlas.<atlas.k>.80.avif
```

A strip is every screen of one set at 160 × 90, left to right in the order of `x`. The atlas is the first screen of every set at 80 × 45, `columns` across, in the order of `sets`.

The keys for styles, genres and screen types are in `data/taxonomy.json`.
