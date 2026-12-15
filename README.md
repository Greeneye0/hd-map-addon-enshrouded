# HD Map and Minimap - The Worst Addon

![HD Map and Minimap](images/00-header.jpg)

An add-on for [The Worst Map Mod](https://github.com/Greeneye0/worst-map-mod-enshrouded) for Enshrouded: the World Map and the minimap as a photo of Embervale, taken from straight above in the game itself.

- **The whole world from above**: all 10 km by 10 km of it, at 4 pixels a meter.
- **On the World Map and the minimap**, at every zoom level.
- **Everything else stays on top**: pins, markers, roads, water, level areas, regions and the fog of war.
- **The Shroud for your Flame level**: rose is deadly Shroud, gray isn't.
- **One switch**: Settings > World Map > HD Map.

The standalone add-on holds only the pictures (about 420 MB). The optional Kiln download also includes controls for the pictures. The map mod draws them.

![The game's map and the HD Map](images/01-hd-off-on.jpg)
![Zoomed in](images/02-zoomed-in.jpg)
![Your base on the map](images/02b-base-photo.jpg)
![Shroud by Flame level](images/03-shroud-flame-level.jpg)

![Shroud on the Map: 100% and 0%](images/03b-shroud-on-map.jpg)
![Minimap on the HUD](images/07-minimap.jpg)
![Minimap states](images/07b-minimap-states.jpg)

## Standalone install

Download: [Nexus Mods](https://www.nexusmods.com/enshrouded/mods/515) or this repository's [Releases](https://github.com/Greeneye0/hd-map-addon-enshrouded/releases).

1. Install [The Worst Map Mod](https://www.nexusmods.com/enshrouded/mods/220) 1.3.69 or newer first and start the game once.
2. Close Enshrouded.
3. Copy the `greeneye` folder from the zip into the game folder (Steam: right-click Enshrouded > Manage > Browse local files). `hdworld.pak` and `hdzones.bin` end up in `greeneye\unlock-map-markers`.
4. Start the game, open the map (M), click the cog in the Map Key and turn on **HD Map** under World Map.

Works the same on Windows and Linux. Servers need nothing.

To uninstall, delete `hdworld.pak` and `hdzones.bin` from `greeneye\unlock-map-markers`.

## Kiln install

1. Install Kiln's Greeneye runtime and The Worst Map Mod **1.3.73 with HD integration or newer** in your client profile.
2. Import `hd-map-addon-kiln-1.1.1.zip` and enable **HD Map and Minimap** in the same profile. If you use the combined `worst-map-with-hd-1.3.73.kilnpack`, it already includes both components and the optional TWMM controls.
3. Start the game and enter a world. Choose **Mods → HD Map and Minimap → Enable HD Map**, or use **Settings → HD Map and Minimap**. The map cog and Kiln share the same preferences. The Shroud slider also follows Deshrouded while it is active.

With TWMM's Kiln controls installed, you can also go to **Settings → The Worst Map Mod → World Map**. The first rows control the HD map and Shroud coverage. Use **HD map links** to open the add-on settings or visit Nexus Mods.

**Disable HD Map** returns both maps to ordinary terrain. The Kiln entry stays loaded so you can turn the photos back on. Restart the game after changing image packs. No additional keys, server install or separate copy of the images is required. The original standalone ZIP still works without Kiln.

### Build the Kiln download

From this checkout, run `./kiln/build.ps1` on Windows with a .NET SDK, Python 3.11+ and the Kiln runtime installed. Pass `-Kiln` with the runtime folder if outside the default Steam library. Put the original standalone ZIP in `dist/` first. The build checks both image headers, packages the existing images with the listing preview and companion, and compares the packaged files with the staged files using SHA-256.

## Known limits

- The pictures show the world as it is in a new game: no player bases, nothing you have dug or built.
- They were taken in the game version of December 2026. Where a game update changes the land, the pictures are out of date until the add-on is updated.
- Treetops and tall buildings away from the middle of a shot lean a little, as in any aerial photo.
- Dungeon maps and the Hollow Halls keep the map mod's own drawings.

## How it was made

Every picture is a screenshot of the game with the camera looking straight down at noon. The world was shot in 64 blocks of 24 pictures each and laid on the game's own ground heights. Blocks under a cloud shadow were shot again and the clearest take kept. The seven Ancient Spires each have a shot of their own from directly above.

The scripts are in `tools/`. They drive a development build of the map mod and are kept here as a record; they are not needed to use the add-on.

| Script | What it does |
| --- | --- |
| `world_capture.py` | plans the blocks and takes the shots |
| `stitch.py`, `world_stitch.py` | lay the shots on the ground heights, one picture per block |
| `world_merge.py` | merges repeat takes of a block |
| `landmarks.py` | the straight-down shots of the spires |
| `make_hdworld_pack.py` | balances the blocks and writes `hdworld.pak` and `hdzones.bin` |
| `make_nexus_images_hdmap.py` | the listing images |
