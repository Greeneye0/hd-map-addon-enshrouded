# HD Map and Minimap - The Worst Addon

Use aerial images on the world map and minimap. Importing your settings now preserves the exact Shroud percentage from Deshrouded.

## One ZIP for standalone and Kiln

[HD Map 1.4.3](https://www.nexusmods.com/enshrouded/mods/515?tab=files) works on its own in single player, hosted worlds and on dedicated servers. Only the player using the map needs to install it. The Worst Map Mod and Kiln are both optional.

**Standalone** — Close Enshrouded and extract the entire HD Map ZIP beside `enshrouded.exe`, keeping the folders intact. The pictures are in `greeneye/hd-map`. With The Worst Map Mod, use version 1.5.4 or newer.

**Kiln** — Import the ZIP with **Add Mod** and enable HD Map. Enter a world before changing the settings. If The Worst Map Mod is installed, it handles both maps using the same pictures.

**New in 1.4.3** — Base photos now show your whole base, right up to its border, thanks to a report by spyke1021. They used to fade out over the last 8 m. Open the World Map in your base to get the new photo. The pictures of the world haven't changed. With The Worst Map Mod, updating that mod to 1.5.7 is enough.

**New in 1.4.2** — With Minimap Rotation on Camera Up, north on the minimap now matches the game's compass exactly, also while you move sideways or turn. Reported by AM1908. The pictures haven't changed. With The Worst Map Mod, updating that mod to 1.5.6 is enough.

**New in 1.4.1** — The Weather text under the minimap works again; since the game's December 1 update it always said "Clear". The coordinates under the minimap are about as large as the time. Both were reported by ewabs. The pictures haven't changed. With The Worst Map Mod, updating that mod to 1.5.5 is enough.

**New in 1.4.0** — New pictures of the whole world, sharper at every zoom and without the pale haze some regions had. An optional extra download has 8 pixels a meter for 4K screens, suggested by IsaacOscar. The map gets sharp about twice as fast after moving or zooming, and base photos come out without haze or dust. The Kiln launcher tells you when a new version is out. With The Worst Map Mod, update that mod to 1.5.4.

**New in 1.3.5** — Base Photo > Update now works however you open the map, also through the inventory with a controller, thanks to a report by IsaacOscar. The language follows the game's own setting (reported by hshemaleh), Shroud that Deshrouded 1.1.0 cleared for good is gone from both maps, and settings changed in the Kiln launcher reach the game (thanks to JoteRuso). With The Worst Map Mod, update that mod to 1.5.0.

**New in 1.3.4** — Base Photo > Update now also works in the Settings you open while playing, thanks to a report by IsaacOscar. The photo is taken the next time you open the World Map in that base. With The Worst Map Mod, updating that mod to 1.4.9 is enough.

**New in 1.3.3** — The HD map no longer turns itself off after two short sessions, thanks to a report by xdevourx. If yours disappeared after the last update, this one brings it back. With The Worst Map Mod, updating that mod to 1.4.8 is enough.

**New in 1.3.2** — Base photos keep their own colors, thanks to a report by FWSWBN: a base that fills the photo no longer turns green like the grass under it. With The Worst Map Mod, updating that mod to 1.4.7 is enough.

**New in 1.3.1** — The open World Map no longer slows the game down, thanks to a report by aerospace, and the borders around Shroud islands are smooth, reported by IsaacOscar. With The Worst Map Mod, updating that mod to 1.4.6 is enough.

**New in 1.3.0** — Day and Night Map (off by default) turns the map dark from nightfall until dawn. Player name size under Minimap scales other players’ names on both maps from 0% to 150%. Set it to 0% to hide the names and keep the arrows. Thanks to Oller222 for the suggestion!

### 8 pixels a meter (optional)

Only for 4K screens, from about 1,800 pixels high: twice the detail when you zoom all the way in. On smaller screens the map looks the same without it. Extract [`HD-Map-8px-1.4.0.zip`](https://github.com/Greeneye0/hd-map-addon-enshrouded/releases/tag/v1.4.0) (940 MB, made for 1.4.0 and all newer versions) beside `enshrouded.exe` as well. It adds `greeneye/hd-map/hdworld_8px.pak`; delete that file to remove it. In Kiln, add this ZIP after the first one. That needs Kiln 0.2.0-dev.33.39 or newer.

### Switching from standalone to Kiln

Leave `greeneye/unlock-map-markers` in place. Follow [The Worst Map Mod's migration steps](https://github.com/Greeneye0/worst-map-mod-enshrouded#switching-from-standalone-to-kiln) first, then add the HD ZIP to the same profile. Check the terrain in game before removing an older HD add-on.

**Already using Kiln?** Import the updated ZIP into the same profile with **Add Mod**. Keep the single **HD Map and Minimap** entry enabled.

![HD Map and Minimap](images/00-header.jpg)

An add-on for [The Worst Map Mod](https://github.com/Greeneye0/worst-map-mod-enshrouded) for Enshrouded: the World Map and the minimap as a photo of Embervale, taken from straight above in the game itself.

- **The whole world from above**: all 10 km by 10 km of it, at 4 pixels a meter, or 8 with the optional download.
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

Every picture is a screenshot of the game with the camera looking straight down, at noon for the day map and at midnight for the night map. The day pictures were taken again for 1.4.0: about 3,100 shots from 1,500 m up, each at 8 pixels a meter, with clear weather and without haze or dust, laid on the game's own ground heights. The Ancient Spires each have a shot of their own from directly above. The 4 pixel map is made from the same shots. The night pictures are the ones from 1.3.0.

| Script in `tools/` | What it does | Can you run it? |
| --- | --- | --- |
| `unpack_hdmap.py` | takes the released `hdworld.pak` and `hdzones.bin` apart | yes |
| `make_8px_file.py` | takes the finest level of an 8 pixel pack into a file of its own, `hdworld_8px.pak` | yes |
| `make_hdworld_pack.py` | blends pictures and writes `hdworld.pak` and `hdzones.bin` | yes |
| `strip_lod0.py` | drops the finest level of a pack (how the night pack ships) | yes |
| `capture8.py`, `extra8.py`, `spots8.py` | plan and take the shots of the 1.4.0 pictures | no |
| `fogheight.py`, `nodust.py`, `dust8.py`, `fogread.py` | hold haze and dust off while the shots are taken | no |
| `stitch8.py`, `light8.py`, `pack8.py` | lay those shots on the ground heights, even out their light and write the packs | needs your own shots and heights |
| `world_capture.py`, `reshoot_high.py`, `landmarks.py` | the same for the older pictures (the night ones are still from these) | no |
| `heights.py` | reads the ground heights from the game's voxel data | no |
| `stitch.py`, `world_stitch.py`, `world_merge.py` | lay the shots on the ground heights and merge repeat takes | needs your own shots and heights |
| `make_nexus_images_hdmap.py` | the listing images | no |

The capture scripts are here as a record. They need development tools for the camera, flight and weather that aren't published, and data taken from the game's own files.

## Make your own pictures

You can change the released pictures or replace them with your own, at a higher resolution if you like. You need Python 3 with `numpy` and `opencv-python`. Run these in `tools/`, with `hdworld.pak` and `hdzones.bin` from the `greeneye/hd-map` folder of the download.

1. Rebuild the Shroud zone data. This writes `fogzone_level.npy` and `fogZoneNormal.png` beside the scripts.

   ```
   python unpack_hdmap.py zones hdzones.bin
   ```

2. Export the pictures, either the whole world (100 pictures, about 400 MB) or only the squares that touch an area, given as west, south, east and north in the World Map's coordinates.

   ```
   python unpack_hdmap.py pictures hdworld.pak mypictures 3400 1100 4000 1700
   ```

3. Edit, enlarge or replace the `.jpg` files. Each has a `.json` beside it with its west and south edge in meters and its pixels per meter (`ppm`). If you double a picture's size, double its `ppm` too. Pure black means "no picture here".

4. Build the new pack. `HDW_PPM` is the finest level's pixels per meter, `HDW_W` the folder with your pictures. `HDW_NOSEA` skips a color correction the released pictures already have.

   ```powershell
   $env:HDW_PPM = 8; $env:HDW_W = "mypictures"; $env:HDW_NOSEA = 1
   python make_hdworld_pack.py mypack world
   ```

5. Close the game, keep a copy of the original `hdworld.pak`, and put yours in its place. If there is also an `hdworld.pak` in `greeneye/unlock-map-markers`, The Worst Map Mod 1.5.3 and older use that one first.

Good to know:

- Try a small area first. Where your pack has no pictures, the map shows the game's own terrain.
- `HDW_PPM` can be 1, 2, 4 or 8. Keep the pack under 4 GB.
- The mod loads the level that suits the zoom. At 2560x1600 even the closest zoom uses the 4 pixel level; an 8 pixel level comes in from about 1,800 pixels of screen height, zoomed all the way in.
- The night pictures only work next to a day pack with the same resolution. Otherwise the map stays on the day pictures.
- The file formats are described at the top of `make_hdworld_pack.py`.
