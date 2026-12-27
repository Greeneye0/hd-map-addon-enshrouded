# HD Map and Minimap - The Worst Addon

Use aerial images on the world map and minimap. Importing your settings now preserves the exact Shroud percentage from Deshrouded.

## One ZIP for standalone and Kiln

[HD Map 1.3.5](https://www.nexusmods.com/enshrouded/mods/515?tab=files) works on its own in single player, hosted worlds and on dedicated servers. Only the player using the map needs to install it. The Worst Map Mod and Kiln are both optional.

**Standalone** — Close Enshrouded and extract the entire HD Map ZIP beside `enshrouded.exe`, keeping the folders intact. The pictures are in `greeneye/hd-map`. With The Worst Map Mod, use version 1.4.5 or newer.

**Kiln** — Import the ZIP with **Add Mod** and enable HD Map. Enter a world before changing the settings. If The Worst Map Mod is installed, it handles both maps using the same pictures.

**New in 1.3.5** — Base Photo > Update now works however you open the map, also through the inventory with a controller, thanks to a report by IsaacOscar. The language follows the game's own setting (reported by hshemaleh), Shroud that Deshrouded 1.1.0 cleared for good is gone from both maps, and settings changed in the Kiln launcher reach the game (thanks to JoteRuso). With The Worst Map Mod, update that mod to 1.5.0.

**New in 1.3.4** — Base Photo > Update now also works in the Settings you open while playing, thanks to a report by IsaacOscar. The photo is taken the next time you open the World Map in that base. With The Worst Map Mod, updating that mod to 1.4.9 is enough.

**New in 1.3.3** — The HD map no longer turns itself off after two short sessions, thanks to a report by xdevourx. If yours disappeared after the last update, this one brings it back. With The Worst Map Mod, updating that mod to 1.4.8 is enough.

**New in 1.3.2** — Base photos keep their own colors, thanks to a report by FWSWBN: a base that fills the photo no longer turns green like the grass under it. With The Worst Map Mod, updating that mod to 1.4.7 is enough.

**New in 1.3.1** — The open World Map no longer slows the game down, thanks to a report by aerospace, and the borders around Shroud islands are smooth, reported by IsaacOscar. With The Worst Map Mod, updating that mod to 1.4.6 is enough.

**New in 1.3.0** — Day and Night Map (off by default) turns the map dark from nightfall until dawn. Player name size under Minimap scales other players’ names on both maps from 0% to 150%. Set it to 0% to hide the names and keep the arrows. Thanks to Oller222 for the suggestion!

### Switching from standalone to Kiln

Leave `greeneye/unlock-map-markers` in place. Follow [The Worst Map Mod's migration steps](https://github.com/Greeneye0/worst-map-mod-enshrouded#switching-from-standalone-to-kiln) first, then add the HD ZIP to the same profile. Check the terrain in game before removing an older HD add-on.

**Already using Kiln?** Import the updated ZIP into the same profile with **Add Mod**. Keep the single **HD Map and Minimap** entry enabled.

![HD Map and Minimap](images/00-header.jpg)

An add-on for [The Worst Map Mod](https://github.com/Greeneye0/worst-map-mod-enshrouded) for Enshrouded: the World Map and the minimap as a photo of Embervale, taken from straight above in the game itself.

- **The whole world from above**: all 10 km by 10 km of it, at 4 pixels a meter.
- **On the World Map and the minimap**, at every zoom level.
- **Everything else stays on top**: pins, markers, roads, water, level areas, regions and the fog of war.
- **The Shroud for your Flame level**: rose is deadly Shroud, gray isn't.
- **One switch**: Settings > World Map > HD Map.

One ZIP includes the pictures and optional Kiln controls.

![The game's map and the HD Map](images/01-hd-off-on.jpg)
![Zoomed in](images/02-zoomed-in.jpg)
![Your base on the map](images/02b-base-photo.jpg)
![Shroud by Flame level](images/03-shroud-flame-level.jpg)

![Shroud on the Map: 100% and 0%](images/03b-shroud-on-map.jpg)
![Minimap on the HUD](images/07-minimap.jpg)
![Minimap states](images/07b-minimap-states.jpg)

## Map controls

With TWMM's Kiln controls installed, you can also go to **Settings → The Worst Map Mod → World Map**. The first rows control the HD map and Shroud coverage. Use **HD map links** to open the add-on settings or visit Nexus Mods.

Turning **Use HD Map** off returns both maps to ordinary terrain. The Kiln entry stays loaded so you can turn the photos back on. Restart the game after changing image packs. No additional keys, server install or separate copy of the images is required. The original standalone ZIP still works without Kiln.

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
