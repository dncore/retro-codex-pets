English | [简体中文](README.zh-CN.md)

# Retro Codex Pets

Five pixel-art pets for the Codex CLI and ChatGPT desktop pets, built from the original console sprite art of the games they depict: two androids from *The Ninja Warriors*, X himself from *Mega Man X*, and two of X's armors from *Mega Man X4*. Every pet is a complete V2 package — idle, running both ways, waving, jumping, failing, waiting, working, reviewing, and all sixteen gaze poses — so it reacts to what the agent is doing instead of just standing there. Each package also ships a **V1 compatibility sheet** (`spritesheet-v1.webp`) for the ChatGPT web **Upload pet** picker, which still requires the 9-row `1536x1872` layout.

Each preview below is the real pet, animated with the per-frame timings from the table further down.

## Kunoichi

![Kunoichi: idle, running right, running left, waving, jumping, waiting, failed, working, review, and the gaze sweep](previews/nw-kunoichi.gif)

Crimson armored android with twin kunai. `nw-kunoichi` — *The Ninja Warriors*

## Ninja

![Ninja: idle, running right, running left, waving, jumping, waiting, failed, working, review, and the gaze sweep](previews/nw-ninja.gif)

Heavy steel android with extendable forearm blades. `nw-ninja` — *The Ninja Warriors*

## X (Fourth Armor)

![X in the Fourth Armor: idle, running right, running left, waving, jumping, waiting, failed, working, review, and the gaze sweep](previews/x4-fourth-armor.gif)

White-and-gold armor with the Plasma Buster and hover boots. `x4-fourth-armor` — *Mega Man X4*

## X (Ultimate Armor)

![X in the Ultimate Armor: idle, running right, running left, waving, jumping, waiting, failed, working, review, and the gaze sweep](previews/x4-ultimate-armor.gif)

Violet armor with the golden wing crest and the Nova Strike. `x4-ultimate-armor` — *Mega Man X4*

## Mega Man X

![Mega Man X: idle, running right, running left, waving, jumping, waiting, failed, working, review, and the gaze sweep](previews/mega-man-x.gif)

Classic blue armor and the X-Buster arm cannon. `mega-man-x` — *Mega Man X*

## Install

### macOS, Linux, or Git Bash

```sh
curl -fsSL https://raw.githubusercontent.com/dncore/retro-codex-pets/main/install.sh | bash
```

That copies all five pets into `$CODEX_HOME/pets` (`~/.codex/pets` by default). Then open the ChatGPT/Codex desktop app, choose your pet under **Settings -> Pets** (or **Settings -> Appearance -> Pets**), and type `/pet` to bring it out.

Install only some of them, or run from a checkout:

```sh
# named pets only
curl -fsSL https://raw.githubusercontent.com/dncore/retro-codex-pets/main/install.sh | bash -s nw-kunoichi x4-ultimate-armor

# list the ids, or see the options
curl -fsSL https://raw.githubusercontent.com/dncore/retro-codex-pets/main/install.sh | bash -s -- --list

# from a clone: copies from the checkout instead of downloading
git clone https://github.com/dncore/retro-codex-pets && cd retro-codex-pets && ./install.sh
```

### Windows (PowerShell)

```powershell
irm https://raw.githubusercontent.com/dncore/retro-codex-pets/main/install.ps1 | iex
```

That copies the pets into `$env:CODEX_HOME\pets` (or `%USERPROFILE%\.codex\pets` when `CODEX_HOME` is unset). From a checkout you can also run `.\install.ps1`, or `.\install.ps1 nw-ninja x4-fourth-armor` to install a subset. In the ChatGPT/Codex desktop app, open **Settings -> Pets**, refresh custom pets if needed, and select your pet; type `/pet` to show it.

`CODEX_HOME` picks the Codex data directory, and `PET_REF` picks a branch or tag to download from:

```sh
CODEX_HOME=/tmp/codex-test ./install.sh      # install somewhere else
PET_REF=some-branch ./install.sh             # or: a branch, or a tag
```

```powershell
$env:CODEX_HOME = 'D:\codex-test'; .\install.ps1
$env:PET_REF = 'some-branch'; .\install.ps1
```

The installers stage the whole package and swap it into place only once the files have arrived, so a dropped connection cannot leave you with half a pet. To remove one:

```sh
rm -rf "${CODEX_HOME:-$HOME/.codex}/pets/nw-ninja"
```

```powershell
Remove-Item -Recurse -Force "$HOME\.codex\pets\nw-ninja"
```

Installing by hand is copy `pets/<id>/pet.json` and `pets/<id>/spritesheet.webp` into `~/.codex/pets/<id>/` on macOS/Linux, or `%USERPROFILE%\.codex\pets\<id>\` on Windows. `spritesheet-v1.webp` is optional for the desktop app but is the file to upload to ChatGPT web (below). Official docs: [ChatGPT / Codex pets](https://learn.chatgpt.com/docs/pets).

## Use in ChatGPT web (Upload pet)

The desktop app's local custom pets and the web **Upload pet** picker are two different paths:

- **Desktop app (macOS and Windows)** reads the local folder you installed above: `pet.json` + V2 `spritesheet.webp` (`1536x2288`, 11 rows, 73 required frames plus the neutral frame, with all 16 gaze poses).
- **ChatGPT web** (or the web-style **Settings -> Personalization -> Pet -> Select pet -> Upload pet** picker reached from the ChatGPT app) requires a transparent PNG or WebP **exactly `1536x1872`** — the V1 8×9 layout with 57 frames and no gaze rows. Uploading the `1536x2288` V2 sheet there is rejected.

For that picker, upload **`pets/<id>/spritesheet-v1.webp`** from this repository (or from the installed folder, since the installers copy it alongside the V2 package). It is derived deterministically from the V2 sheet: rows 0-8 are kept, rows 9-10 are dropped, and **row 0 column 6 is cleared to fully transparent** because that cell is an unused slot in V1 and must not contain artwork. A naive crop of the top nine rows is not a valid V1 sheet: V1 validation fails it with `idle row 0 unused column 6 is not transparent`.

The V1 compatibility sheet has the nine standard animations only; look-direction poses exist only in the V2 sheet used by the desktop app.

## Windows desktop fallback (V1 packages)

Some Windows desktop builds silently omit valid V2 custom pets from **Settings -> Pets**, even though the same folder works on macOS (openai/codex#33220). If that is what you are seeing, install the standalone **V1 fallback builds** from `pets-v1/`:

```powershell
# from a clone
.\install.ps1 -V1

# or straight from the web
iex "& { $(irm https://raw.githubusercontent.com/dncore/retro-codex-pets/main/install.ps1) } -V1"
```

On macOS/Linux the same builds can be installed from a checkout with `./install.sh --v1`.

Each V1 fallback is a complete package of its own (`pet.json` with `"spriteVersionNumber": 1` and a `1536x1872` `spritesheet.webp`). It installs as `<id>-v1` — for example `mega-man-x-v1`, shown as **Mega Man X (V1)** — so it sits next to the V2 package instead of replacing it. In **Settings -> Pets**, pick the entry whose name ends in **(V1)**. The fallback plays the nine standard animations at `192x208` cells in an 8×9 grid; it has no 16 gaze poses. If your Windows build already shows the V2 pets, keep using V2; the fallback is only a compatibility path. Do not just change `spriteVersionNumber` to `1` on a V2 package — its 11-row sheet would be read with the wrong layout.

To install one by hand, copy `pets-v1/<id>/` into `%USERPROFILE%\.codex\pets\<id>-v1\`.

## What's in a pet

A pet package is a folder named after its id, holding a `pet.json` manifest and the V2 spritesheet. These pets are all **sprite version 2** (V2), the atlas format that adds the gaze poses; each folder also carries `spritesheet-v1.webp`, the 9-row web-compatibility export, which the desktop app ignores because the manifest points at `spritesheet.webp`. A separate set of full V1 packages lives in `pets-v1/<id>/` for the Windows fallback and for anyone who needs a manifest-addressed 9-row build.

```json
{
  "id": "nw-kunoichi",
  "displayName": "Kunoichi",
  "description": "Kunoichi (クノイチ) - agile female ninja android from The Ninja Warriors, sleek crimson armor with dual kunai blades and deadly acrobatic combat.",
  "spriteVersionNumber": 2,
  "spritesheetPath": "spritesheet.webp"
}
```

The V2 spritesheets are `1536x2288` WebP, losslessly encoded, 15-40 KB each — small enough that shipping them costs less than a screenshot. Each is an 8-column by 11-row grid of `192x208` cells: 73 required animation frames plus the neutral frame in row 0 column 6, leaving 14 other cells fully transparent. The V1 exports are `1536x1872` (8×9, 57 required frames, 15 transparent cells).

| Row | Track | Frames | Per-frame duration | What it means |
|----:|-------|-------:|--------------------|---------------|
| 0 | idle | 6 (+1 neutral) | 280, 110, 110, 140, 140, 320 ms | resting breath; column 6 is the neutral slot |
| 1 | running-right | 8 | 120 ms, last frame 220 ms | travelling right |
| 2 | running-left | 8 | 120 ms, last frame 220 ms | travelling left |
| 3 | waving | 4 | 140 ms, last frame 280 ms | hello |
| 4 | jumping | 5 | 140 ms, last frame 280 ms | launch and land |
| 5 | failed | 8 | 140 ms, last frame 240 ms | something broke |
| 6 | waiting | 6 | 150 ms, last frame 260 ms | blocked on you |
| 7 | running | 6 | 120 ms, last frame 220 ms | a task is in progress |
| 8 | review | 6 | 150 ms, last frame 280 ms | inspecting finished work |
| 9-10 | look | 8 + 8 | not timed | sixteen gaze poses, 22.5° apart clockwise from straight up |

A few details that matter if you draw your own:

- **Row 0 column 6 is the neutral slot; column 7 must be empty.** A V2 idle row plays columns 0-5. All five pets fill column 6 with a resting/neutral pose and leave column 7 fully transparent: new V2 guidance asks for that neutral frame for compatibility with desktop-generated pets, and the desktop-bundled `validate_atlas.py --require-v2` rejects an empty column 6 with `idle row 0 column 6 is empty or too sparse` (the newer `work-pets` 0.1.10 validator accepts an empty cell for existing sheets but still recommends filling it). A pointer with no direction falls back to idle, not to this cell. In the **V1** export the same cell is unused instead, so `spritesheet-v1.webp` clears it to transparent.
- **The gaze rows are poses, not an animation.** Codex picks one by pointer angle, which is why the preview sweeps through all sixteen for you.
- **The idle timings are the authored ones.** Codex's own table multiplies those six durations by six and stretches the breath into something very slow; the preview GIFs use the authored timings.
- **Waving, jumping, failed and review are moments.** They play their row a few times and then settle back into idle. Waiting and the two running rows are conditions, and loop for as long as the condition holds.

## Rebuilding the previews

```sh
python3 -m pip install pillow numpy
python3 tools/make_v1_sheets.py                      # rebuilds pets/<id>/spritesheet-v1.webp and pets-v1/<id>/
python3 tools/make_v1_sheets.py --check              # verifies the V1 sheets and packages against the V2 sheets
python3 tools/check_packages.py                      # validates V2 + V1 packages
python3 tools/make_previews.py                       # writes previews/<id>.gif
python3 tools/make_previews.py --scale 3 --background paper
```

The generator reads each package's own manifest and spritesheet, plays the tracks with the durations above, and composites a 2x nearest-neighbour card on a checkerboard so the transparency is visible. Options: `--pets-dir`, `--out-dir`, `--pets`, `--scale`, `--background {checker,paper,ink}`.

Every preview records the SHA-256 of the atlas it was built from in a GIF comment, and CI compares that against the atlas actually shipping. A preview that has fallen behind its spritesheet fails the check instead of being published.

## Making your own from other sprites

[`skills/sprite-to-codex-pet/`](skills/sprite-to-codex-pet/) is the agent skill these pets were built with, published here alongside them. Feed it a sprite sheet from a console game, a MUGEN pack, or your own pixel art, and it walks an agent through the whole job: chroma-keying the background without eating the character's own colours, cutting the frames out of the original art, scaling by whole-number nearest neighbour, anchoring every frame so the pet stops jittering, choosing which original frames are the wave and which are the failure, compositing the poses the original art does not have, and assembling the atlas.

It ships with a spec of the v2 atlas (plus the V1 web-export rule), twenty-four documented pitfalls with their fixes, and four scripts — an atlas doctor, a chroma cleaner, a quick checker, and a loop-preview generator:

```sh
git clone https://github.com/dncore/retro-codex-pets /tmp/rp
cp -R /tmp/rp/skills/sprite-to-codex-pet ~/.claude/skills/     # or ~/.gemini/config/skills/
python3 -m pip install pillow numpy
python3 ~/.claude/skills/sprite-to-codex-pet/scripts/pet_doctor.py path/to/spritesheet.webp
```

See the [skill's README](skills/sprite-to-codex-pet/README.md) for what each script does and the one place its drift metric can mislead you.

## Credits and rights

The sprite art in these pets comes from the original console sprite art of the games they depict: *The Ninja Warriors* (Taito) and *Mega Man X* and *Mega Man X4* (Capcom). The characters, the designs, the original sprites, and the names belong to their owners. No original artwork is claimed here, and no ownership of any of it is asserted.

This is a personal, non-commercial fan project:

- **No profit of any kind.** Nothing here is sold, licensed, sponsored, or monetized — no ads, no paid tiers, no donations, no affiliate links, no revenue.
- **No affiliation.** This is not authorized by, endorsed by, or connected to Taito, Capcom, or OpenAI.
- **Non-commercial use only.** The packages are published so that other people can use the same pets with their own Codex install. They are not licensed for commercial use or for inclusion in anything sold.
- **Removal on request.** If you hold the rights to this material and want it taken down, open an issue and it will be removed.

The games themselves are published and re-released by their rights holders, and that is the only place these characters are officially available.

## License

The scripts and manifests are MIT — see [LICENSE](LICENSE). That grant covers the code in this repository, not the artwork; the characters and the sprites they are built from belong to their owners, as set out above.
