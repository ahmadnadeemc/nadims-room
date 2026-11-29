# Private Founder Studio

A parametric model of a 12 ft x 12 ft x 11 ft room in Lahore. One Python model produces the interactive
viewer, the drawings, the schedules, the clearance report, the Blender renders and the 3D files.

## Web copy

<https://ahmadnadeemc.github.io/nadims-room/> opens the viewer in any browser, while the repository is public.
It is built with `python build_site.py` (output in `site/`) and published from the `gh-pages` branch. It has every
posture and screen position, but the other dimensions are fixed, and the drawings and schedules show the default
design. Rebuild and publish again after a design change.

## Run the viewer

```
python serve.py
```

Open <http://127.0.0.1:8820>. The page loads the three.js library from cdn.jsdelivr.net, so it needs an
internet connection. The model, textures and drawings are all generated locally. Restart `serve.py` after
changing any Python file.

| Task | Where |
|---|---|
| Orbit, walk, plan, wall sections, perspective / orthographic | Top bar |
| Workstation postures, screens pushed back or pulled forward, named views, renders, PNG and GLB export | Views tab |
| Eight lighting scenes, group brightness and colour temperature | Light tab |
| Video-call camera: position, height, field of view, tilt, seat, key light, exposure, depth of field | Camera tab |
| Walls, furniture, power / HDMI / network layers, dimensions, sound coverage | Layers tab |
| Posture, screen pull, soundbar, subwoofer, displays, doors, finishes, brand, your height, AC size, key dimensions | Design tab |
| Live drawings (SVG, PNG) and schedules (CSV) | Drawings tab |
| Clearances, connections, battery runtime, cable lengths | Report tab |
| Click any object | Name, size and notes |

## Single objects (asset studio)

Open <http://127.0.0.1:8820/asset.html> to turn one object by itself. The first is the iPhone 17 Pro Max,
built in `core/assets/iphone.py` from the figures on Apple's published dimensional drawing (the drawing
itself is not stored here, the Apple logo is traced from it for private use only, and finish colours are approximate). The camera
shelf, back window and lens rings follow outlines read from the drawing; the lock screen is original artwork in
the iOS layout; surface treatment was matched by eye to product photographs, which are not stored here. Rebuild it with
`python -m core.asset_scene`; render it on a GPU machine with `ASSET=iphone_cosmic_orange bash
cloud/run_on_gpu.sh` after `python build.py --package`. The same model stands on the
magnetic stand on the desk in the room (view 22); change it in one place and both follow.

Before rendering an object, review it from every side: in the asset page console,
`(await import("./shots.js")).shoot(save)` takes the 32 angles in `web/shots.js`. Pictures in
`out/renders_assets/iphone` (13 views, the main ones 3840 pixels on the long side, plus Deep Blue and Silver
pairs) were rendered on a Runpod A40 on 2026-11-28. `core/asset_scene.py` places copies of the one phone model
through `instances`; each view picks a set (grey sweep, black, bottom or wooden table).

## Rebuild the files (no GPU needed)

```
python build.py
```

```
python build.py --export --package
```

The first command rebuilds the model, drawings and schedules. `--export` also writes the Blender, GLB and
OBJ files without rendering. `--package` writes `out/cloud_package.zip` for a GPU machine. Change the design
from the command line with `--set`, for example `--set soundbar_pos=sofa --set tv_bottom=35`.

`build.py` overwrites `out/`, so copy anything you want to keep before rebuilding with other options.
Changes made in the viewer stay in the browser; use `--set` to bake them into files.

## Render (needs a GPU)

Rendering uses Blender Cycles and **refuses to fall back to the CPU**.

* On this computer, only if it has a supported GPU: `python build.py --render`
* On a Linux GPU machine: unzip `cloud_package.zip`, then `bash cloud/run_on_gpu.sh`. Blender must be
  installed there. `VIEWS=01` renders a single view as a test.
* `--device cpu` exists, but is only for a deliberate CPU render.

Tested on a Runpod Pod on 2026-11-28 (RTX 4080 SUPER, image `runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404`,
`startSsh`, port `22/tcp`): start `cloud/selfdelete.sh` on the Pod first, upload the package and
`cloud/remote_setup.sh` to `/root`, run it (one picture by default; `VIEWS=01,04` picks views; `VIEWS=` renders
everything including standing and walking), copy `studio/out/renders` back, then delete the Pod. The `runpodctl` inside
that image could not delete the Pod, which is why the script calls the API directly.

Pictures in `out/renders` are only as current as the last render. Check their dates after a design change.

## Change a finish

`finishes.json` overrides one surface at a time. Slots: `m_counter`, `m_cabinet`, `m_cabinet_body`,
`m_shelf`, `m_shelf_back`, `m_desk` (desk and keyboard platform), `m_panel` (panels behind the screens and
in the counter gap). Keys: `color`, `rough`, `metal`, `draw`, `tex`, `tile`, `wood`.

```json
{ "m_shelf": { "color": "#d8d2c4", "tex": "", "rough": 0.5 } }
```

For a finish taken from a reference picture, save a square, evenly lit crop as `web/tex/<name>.png` and set
`"tex": "<name>"`, `"color": "#ffffff"` and `"tile": [width, height]` in inches. Colours from a photo are an
approximation; match the real material from a physical sample.

## Outputs (`out/`)

* `drawings/founder_studio_drawing_set.pdf` - all sheets, A3, vector
* `drawings/svg`, `drawings/png` - D01-D09 required drawings, plus W01 postures, T01 services, T02 audio, L01 lighting
* `renders/` - perspectives, including standing and walking once rendered
* `schedules/` - dimensions, furniture, equipment, cables, outlets, lighting, power, `clearance_report.md`
* `models/` - `founder_studio.blend` (inches converted to metres, cameras and lights), `.glb`, `.obj`
* `cloud_package.zip` - render script, model states and textures

## Source

| File | Contents |
|---|---|
| `core/params.py` | Every dimension, with status: measured, brief, design, product or assumed |
| `core/arch.py` | Walls, doors, window, ceiling fan, AC |
| `core/joinery.py` | Counter, cabinets, libraries, shelf contents |
| `core/furniture.py` | Desk curve, chair, scale figure, sofa, subwoofer pod |
| `core/tech.py` | Monitors and jointed arms, keyboard platform, walking pad, computers, speakers, camera lights |
| `core/posture.py` | Sitting, relaxed, standing, walking and lapboard geometry |
| `core/materials.py` | Materials and finish slots |
| `core/kit.py` | Shape toolkit for detailed objects |
| `core/assets/` | Detailed monitors and arms, PS5, MacBook, PC, desk items, keyboard, walking pad, plant. These parts are marked `detail` (viewer and renderer only); the older simple solids are kept as `proxy` parts for drawings and checks, so change both when an object moves or changes size |
| `core/services.py` | Trunking, outlets, cable routes |
| `core/scenes.py` | Lighting presets and camera views |
| `core/drawings.py`, `core/sheet.py` | Drawing projection and sheet layout |
| `core/analysis.py` | Clearance, audio, camera, cable and power checks |
| `blender/render.py` | Cycles renderer and 3D export |
| `cloud/run_on_gpu.sh` | Render all views on a GPU machine |
| `web/` | Viewer |

Coordinates: origin at the Wall C / Wall D corner on the floor, X toward Wall B, Y toward Wall A, Z up,
in inches.

## Check changes

```
python verify.py
```

It tests the measured and briefed dimensions, looks for solids colliding in every option variant, runs the
clearance checks and parses every drawing. The collision test covers box-like solids, not curved meshes
such as chair backs, monitor arms, plants or cables.

Requirements: Python 3.10+, Pillow, NumPy; Chrome or Edge for drawing PNG and PDF; Blender 5.x for 3D export
and rendering.

See `DESIGN.md` for the design decisions and open questions. Dimensions need checking on site before
anything is built, and the electrical content is conceptual only.
