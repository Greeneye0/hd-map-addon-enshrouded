# HD Map add-on: Nexus listing draft (2026-12-11, not published)

## Name
Your idea: `HD map and Mini map. The worst addon`

Suggested spelling of it: **HD Map and Minimap - The Worst Addon**
- "Minimap" as one word, as the map mod and the game write it.
- A dash instead of the period: a period inside a Nexus title reads as two titles in search results.
- Alternative that puts the parent mod's name in the search text: **HD Map and Minimap - The Worst Map Mod Addon**

## Summary (Nexus short description, 350 characters at most)
The whole of Embervale as a photo from straight above, on the World Map and the minimap of The Worst Map Mod. Taken in the game itself at 2 pixels a meter, with the Shroud drawn for your Flame level. An add-on: needs The Worst Map Mod.

## Requirements (Nexus "Requirements" box)
- The Worst Map Mod (https://www.nexusmods.com/enshrouded/mods/220), MAPVERSION or newer

## Category / tags
Same category as the map mod (User Interface). Tags: Map, Minimap.

## File
- `hd-map-1.0.0.zip` holding `greeneye\unlock-map-markers\hdworld.pak` (about 131 MB) and `hdzones.bin` (1 MB). No loader, no DLL.
- Mod Manager Download (Vortex): leave OFF until a Vortex install of a data-only zip has been tried. The Enshrouded
  extension places Greeneye zips by their mod.json, and this zip has none.

## Still to fill in before publishing
- `MODID` in description.bbcode (8 Contents links): the new page's number.
- `MAPVERSION`: the map mod release that ships the HD Map setting (the next one; 1.3.65 does not have it).
- `BANNER_IMAGE_URL`: the banner, after it is uploaded to the page.
- Images: banner + annotated gallery shots (whole world, a town close up, the minimap, painted map vs HD side by side).
- The map mod: `kHdMapPage` in src\map_key_panel.cpp to the new page, and a line about the add-on in its description.
- The other 8 descriptions' "More mods" lists, if the add-on should appear there.
- Frame rate with the HD Map on has not been measured: nothing about performance is claimed on the page.

## Images (made 2026-12-11, in `images\`, not uploaded)
Made by `tools\make_nexus_images_hdmap.py` with the map mod's own callout helpers (Georgia bold, gold boxes).
Raw shots are in `raw\`.
- `00-header.jpg`: description banner, "HD MAP & MINIMAP / THE WORST ADDON"
- `01-hd-off-on.jpg`: the game's map beside the HD Map, same spot
- `02-zoomed-in.jpg`: closest zoom, an Ancient Spire from above
- `03-shroud-flame-level.jpg`: rose (deadly) and gray Shroud, at Flame level 1 and 4
- `04-roads.jpg`: Roads off and on
- `05-pins.jpg`: basic pins and roads over the photo
- `06-whole-world.jpg`: the one whole-world shot
- `07-minimap.jpg`: minimap with HD off, on, zoomed out, zoomed in
- `00-preview-16x9.jpg`: the listing's preview tile (1920x1080), same title block as the banner
- `00-nexus-header.jpg`: the 1300x372 page header, wordmark in the top 55%, no subtitle
