HD MAP AND MINI MAP - THE WORST ADDON  -  Enshrouded mod, version 1.2.0
=========================================================================

The World Map as a photo of Embervale from straight above, with the Shroud for your Flame
level and photos of your own bases.

New in 1.2.0: it works on its own. The Worst Map Mod is no longer required. With The Worst
Map Mod installed it is still that mod's add-on, exactly as before.


INSTALL
-------
1. Close Enshrouded.
2. In Steam: right-click Enshrouded > Manage > Browse local files.
   This opens the game folder (the one with enshrouded.exe), usually
   C:\Program Files (x86)\Steam\steamapps\common\Enshrouded
3. Copy everything from this zip into that folder, keeping the folders:
       dbgcore.dll                                 next to enshrouded.exe
       greeneye\hd-map\hd-map.dll
       greeneye\hd-map\mod.json
       greeneye\unlock-map-markers\hdworld.pak     the map pictures (400 MB)
       greeneye\unlock-map-markers\hdzones.bin
       kiln\mods\worst-map-hd\...                  optional Kiln settings entry
4. Start the game and open the map (M).

The pictures go in greeneye\unlock-map-markers whether or not you use The Worst Map Mod.
Every version of that mod reads them there, so adding or removing it later needs no moving.

Client only: install it on your own game. It works in single player, when you host, and on
any dedicated server, with nothing installed on the server. Other players don't need it.

Updating from 1.1.x by hand: copy everything as above. hdworld.pak and hdzones.bin have not
changed since 1.1.0, so you can skip those two if you already have them.

Linux (Steam Deck, Proton, Wine): after copying the files,
1. rename dbgcore.dll to dinput8.dll (Wine never loads the name dbgcore.dll), and
2. in Steam, right-click Enshrouded > Properties > Launch Options and enter
       WINEDLLOVERRIDES="dinput8=n,b" %command%
LINUX.txt in this zip has the full guide.


ON ITS OWN (WITHOUT THE WORST MAP MOD)
--------------------------------------
The game's own World Map gets the HD picture under its fog and markers. Nothing else of the
map changes.

- Settings: the small cog under "People & Places" on the World Map, or Shift+Alt+M.
  With a controller: View on the World Map, then D-pad and A, B to close.
  The bottom hint bar shows the key.
- World Map rows: HD Map on/off, Shroud on the Map, Shroud Island Borders, Base Photo.
- Minimap rows: Show Minimap (off at first) and its look: opacity, scale bar, distances,
  info bar, terrain, border (Thin or Ornate), rotation, player arrow, clock, position.
- Moving the minimap: hold Shift+Alt in play, then drag it, drag its corner to resize, or
  click its cog. Zoom with ] and [ (NumPlus / NumMinus; controller: RS + D-pad Up / Down).
  In play, Shift+Alt+M or LB + D-pad Down opens the minimap's Settings.
- Base photos: open the World Map while standing in your base and a photo of it is taken at
  noon light and put on the map. Base Photo > Update takes a new one.
- Texture memory: the game's UI texture memory is raised from 128 to 256 MB so the pictures
  fit. Add PotatoPC=true under [General] in the settings file to leave it alone.

Settings file: greeneye\hd-map\hd_map.ini. Every key is under [Keys] there and can be
changed; restart the game after editing by hand. Log: greeneye\hd-map\hd_map.log.


WITH THE WORST MAP MOD
----------------------
The Worst Map Mod draws the HD map itself (Map Key > Settings > World Map > HD Map), on the
World Map and the minimap, and this add-on's own code stays off. Nothing changes for you.

Settings are shared. Each mod keeps its own file, and at game start takes the settings both
have (the HD rows, the minimap and its keys) from the other one's file when that one was
changed later. So if you set things up here and add The Worst Map Mod later, it starts with
your settings, and the other way around.


KILN
----
This zip also holds the Kiln settings entry (kiln\mods\worst-map-hd). Copied into the game
folder with the rest, Kiln shows it together with HD Map and Minimap as one row with
"+ Kiln settings", and its settings are under Kiln > Settings. It is optional: everything
works without Kiln.

If you added the add-on to Kiln's own library with Add Mod (The Worst Map Mod inside Kiln),
keep using the 1.1.2 Kiln file from the mod page for that. Don't copy this zip by hand next
to a Kiln library copy of The Worst Map Mod.


REMOVE
------
Delete the folders greeneye\hd-map and kiln\mods\worst-map-hd, and hdworld.pak and hdzones.bin from
greeneye\unlock-map-markers. Leave dbgcore.dll if you use other Greeneye mods.
