# HD Map and Minimap - The Worst Addon

![HD Map and Minimap](images/00-header.jpg)

An add-on for [The Worst Map Mod](https://github.com/Greeneye0/worst-map-mod-enshrouded) for Enshrouded: the World Map and the minimap as a photo of Embervale, taken from straight above in the game itself.

- **The whole world from above**: all 10 km by 10 km of it, at 4 pixels a meter.
- **On the World Map and the minimap**, at every zoom level.
- **Everything else stays on top**: pins, markers, roads, water, level areas, regions and the fog of war.
- **The Shroud for your Flame level**: rose is deadly Shroud, gray isn't.
- **One switch**: Settings > World Map > HD Map.

This add-on holds only the pictures (about 420 MB). The map mod draws them.

![The game's map and the HD Map](images/01-hd-off-on.jpg)
![Zoomed in](images/02-zoomed-in.jpg)
![Your base on the map](images/02b-base-photo.jpg)
![Shroud by Flame level](images/03-shroud-flame-level.jpg)

![Shroud on the Map: 100% and 0%](images/03b-shroud-on-map.jpg)
![Minimap on the HUD](images/07-minimap.jpg)
![Minimap states](images/07b-minimap-states.jpg)

## Install

Download: [Nexus Mods](https://www.nexusmods.com/enshrouded/mods/515) or this repository's [Releases](https://github.com/Greeneye0/hd-map-addon-enshrouded/releases).

1. Install [The Worst Map Mod](https://www.nexusmods.com/enshrouded/mods/220) 1.3.69 or newer first and start the game once.
2. Close Enshrouded.
3. Copy the `greeneye` folder from the zip into the game folder (Steam: right-click Enshrouded > Manage > Browse local files). `hdworld.pak` and `hdzones.bin` end up in `greeneye\unlock-map-markers`.
4. Start the game, open the map (M), click the cog in the Map Key and turn on **HD Map** under World Map.

Works the same on Windows and Linux. Servers need nothing.

To uninstall, delete `hdworld.pak` and `hdzones.bin` from `greeneye\unlock-map-markers`.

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
