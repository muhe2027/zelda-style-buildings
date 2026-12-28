# zelda-style-buildings

Open-source stylized medieval building kit, GLB ready for mini-games.
Bright plaster walls, saturated gabled roofs, warm glowing windows —
built for small village scenes in WeChat/Douyin mini-games, Godot,
Unity, or three.js.

![10_Stable preview](previews/10_Stable.png)

![09_Bakery preview](previews/09_Bakery.png)

## Buildings

| # | Building | Notes |
|---|----------|-------|
| 01 | House | Plaster cottage, red roof, chimney, flower box |
| 02 | Shop | Striped awning, hanging sign, crates |
| 03 | Tavern | Two storeys, balcony, barrels |
| 04 | Church | Stone bell tower, stained-glass windows, spire |
| 05 | Blacksmith | Open forge with fire glow, anvil |
| 06 | Windmill | Tapered tower, four sails |
| 07 | Warehouse | Timber barn doors with cross braces |
| 08 | Watchtower | Stilt legs, railed platform, flag |
| 09 | Bakery | Striped teal awning, bread sign, stone oven, smoking chimney |
| 10 | Stable | Three open stalls, hay loft with pulley, paddock fences, water trough |

Buildings 01–08 ship in [`zelda-buildings.zip`](zelda-buildings.zip)
together with 12 procedural 1K textures and the Blender source
(`zelda-buildings.blend`). Buildings 09–10 are available directly:

- [`glb/09_Bakery.glb`](glb/09_Bakery.glb) — 70 parts, 3,728 triangles,
  self-contained materials, no external textures.
- [`glb/10_Stable.glb`](glb/10_Stable.glb) — 90 parts, 3,680 triangles,
  self-contained materials, no external textures.
- [`scripts/build_09_bakery.py`](scripts/build_09_bakery.py) and
  [`scripts/build_10_stable.py`](scripts/build_10_stable.py) — pure-Python
  generators that rebuild each GLB and its preview
  (stdlib + Pillow, no Blender required):

  ```bash
  pip install pillow numpy
  python3 scripts/build_10_stable.py
  ```

## Usage

Drop any `.glb` into your engine of choice:

- **Godot / Unity** — import the GLB as a scene/prefab; each part is a
  named node (Walls, Roof, Door, WinGlass, …) so you can recolor or
  hide pieces.
- **three.js** — `GLTFLoader` loads the files directly.
- **Mini-game engines** (Cocos Creator, LayaAir) — import as a standard
  glTF model; the low triangle counts keep draw calls and package size
  small.

Models are Y-up, roughly meter-scaled, with the origin at ground level
in the centre of each building, so they can be placed on a ground plane
at `y = 0`.

## Roadmap

One new building every week. Next up: library, potion shop, inn annex.
Issues and pull requests are welcome.

## License

[MIT](LICENSE) — free for personal and commercial use.
