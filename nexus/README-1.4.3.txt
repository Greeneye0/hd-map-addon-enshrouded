HD MAP AND MINI MAP  -  Enshrouded mod, version 1.4.3
=====================================================

The World Map as a photo of Embervale from straight above, with the Shroud for your Flame
level and photos of your own bases.

It works on its own, and with The Worst Map Mod installed it is that mod's add-on.

New in 1.4.3:
- Base photos now show your whole base, right up to its border. They used to fade out over
  the last 8 m. Open the World Map in your base to get the new photo (reported by
  spyke1021).
- The pictures of the world haven't changed, and the optional 8 pixels a meter download stays
  as it is. If you use The Worst Map Mod, updating that mod to 1.5.7 is enough to get the
  fix.

New in 1.4.2:
- Minimap Rotation > Camera Up: north on the minimap now matches the game's compass
  exactly. It was off by up to 9 degrees while you moved sideways, and lagged behind when
  the camera turned (reported by AM1908).
- The pictures of the world haven't changed, and the optional 8 pixels a meter download stays
  as it is. If you use The Worst Map Mod, updating that mod to 1.5.6 is enough to get the
  fix.

New in 1.4.1:
- The Weather text under the minimap works again. Since the game's December 1 update it
  always said "Clear", even in the rain (reported by ewabs).
- The coordinates under the minimap are now about as large as the time and shrink with the
  minimap (suggested by ewabs).
- The pictures of the world haven't changed, and the optional 8 pixels a meter download stays
  as it is. If you use The Worst Map Mod, updating that mod to 1.5.5 is enough to get both
  fixes.

New in 1.4.0:
- New pictures of the whole world, taken again from scratch: sharper at every zoom, and
  without the pale haze some regions had.
- Optional 8 pixels a meter pictures for 4K screens, as a download of their own (suggested
  by IsaacOscar). See "8 PIXELS A METER" below.
- The map gets sharp about twice as fast after moving or zooming.
- Base photos: no more haze, dust or gray sky over your base, night photos match the night
  map, and a world with many bases no longer hitches when it loads. Older photos are taken
  again the next time you open the map there.
- Kiln: the launcher now tells you when a new version is out, and an update through Kiln
  shows the new pictures even with an old copy in the game folder.
- If you use The Worst Map Mod, update that mod to 1.5.4: it draws both maps.

New in 1.3.5:
- Base Photo > Update now works however you open the map. It was gray when a controller
  player got there through the inventory, and automatic base photos weren't taken that way
  either (reported by IsaacOscar).
- The mod's language follows the language set in the game, not only Steam's (reported by
  hshemaleh).
- With Deshrouded 1.1.0, Shroud it cleared for good is gone from the HD map and minimap as
  well.
- Kiln: a setting changed in the launcher now reaches the game (thanks to a report by
  JoteRuso), and the extra button in the pause menu is gone.
- The pictures of the world haven't changed. If you use The Worst Map Mod, update that mod
  to 1.5.0: it draws both maps.

New in 1.3.4:
- Base Photo > Update now also works in the Settings you open while playing, where it was
  always gray. The photo is taken the next time you open the World Map in that base
  (reported by IsaacOscar).
- If you close the map before a photo you asked for is done, it's taken the next time you
  open the map there.
- When you aren't in one of your bases, a line under Base Photo says so.
- The pictures of the world haven't changed. If you use The Worst Map Mod, updating that mod
  to 1.4.9 is enough to get this fix.

New in 1.3.3:
- The HD map no longer turns itself off after two short sessions. Leaving the game normally
  doesn't count as a crash anymore, and after two real crashes in a row it stays off for one
  session only (thanks to a report by xdevourx).
- If your HD map disappeared after the last update, this update brings it back.
- The pictures of the world haven't changed. If you use The Worst Map Mod, updating that mod
  to 1.4.8 is enough to get this fix.

New in 1.3.2:
- Base photos keep their own colors. A base that fills the photo no longer turns green like
  the grass under it, and night photos lose their purple cast (reported by FWSWBN).
- To retake a photo right away, open the World Map in your base and press Update next to
  Base Photo in the settings.
- The pictures of the world haven't changed. If you use The Worst Map Mod, updating that mod
  to 1.4.7 is enough to get this fix.

New in 1.3.1:
- The open World Map no longer slows the game down. A check added in 1.3.0 could take 15 ms
  of every frame (reported by aerospace).
- The pale borders around Shroud islands are smooth now instead of blocky (reported by
  IsaacOscar).
- The pictures haven't changed. If you use The Worst Map Mod, updating that mod to 1.4.6 is
  enough to get both fixes.

New in 1.3.0:
- Day and Night Map (off at first): the map shows a midnight photo of Embervale from
  nightfall until dawn, by the game's own clock. The night pictures are in this zip.
- One download for every way of installing: by hand, with Vortex, or with Kiln's Add Mod.
  All the pictures now sit in the add-on's own folder, greeneye\hd-map.
- Player name size: other players' names on the maps smaller, larger or hidden. Suggested by
  Oller222.
- Map Tips: hide the key hints along the bottom of the World Map.
- Base photos are retaken when ten minutes old, not at every start, and stay with their world.
- Fixed: the HD map could switch off and stay off until a restart (reported by
  IsaacOscar), and the Kiln settings did not load after a fresh install.


INSTALL
-------
1. Close Enshrouded.
2. In Steam: right-click Enshrouded > Manage > Browse local files.
   This opens the game folder (the one with enshrouded.exe), usually
   C:\Program Files (x86)\Steam\steamapps\common\Enshrouded
3. Copy everything from this zip into that folder, keeping the folders:
       dbgcore.dll                          next to enshrouded.exe
       greeneye\hd-map\hd-map.dll
       greeneye\hd-map\mod.json
       greeneye\hd-map\hdworld.pak          the map pictures (420 MB)
       greeneye\hd-map\hdzones.bin
       greeneye\hd-map\hdworld_night.pak    the night pictures (90 MB)
       kiln\mods\worst-map-hd\...           optional Kiln settings entry
4. Start the game and open the map (M).

With The Worst Map Mod: update that mod to 1.5.4 together with this. Older versions don't
know the 8 pixels a meter pictures.

Updating: copy this zip over the old version. The optional 8 pixels a meter file stays where
it is and keeps working.

Updating from 1.2.0 or older: after copying, delete the old pictures hdworld.pak and
hdzones.bin from greeneye\unlock-map-markers (and the folder kiln\mods\worst-map-hd's own
copies, if you had the 1.1.x Kiln file). They only take up space. If you use The Worst Map
Mod and don't update it, they would also keep the old map on the screen.

Client only: install it on your own game. It works in single player, when you host, and on
any dedicated server, with nothing installed on the server. Other players don't need it.

Linux (Steam Deck, Proton, Wine): after copying the files,
1. rename dbgcore.dll to dinput8.dll (Wine never loads the name dbgcore.dll), and
2. in Steam, right-click Enshrouded > Properties > Launch Options and enter
       WINEDLLOVERRIDES="dinput8=n,b" %command%
LINUX.txt in this zip has the full guide.


8 PIXELS A METER (OPTIONAL)
---------------------------
For 4K screens (from about 1,800 pixels high). Zoomed all the way in, the map shows twice the
detail. On smaller screens it looks the same, so you don't need it there.

Download HD-Map-8px as well (940 MB) and copy it into the game folder like this zip. It adds
one file, greeneye\hd-map\hdworld_8px.pak. This zip is still needed. To remove it, delete
that file.


ON ITS OWN (WITHOUT THE WORST MAP MOD)
--------------------------------------
The game's own World Map gets the HD picture under its fog and markers. Nothing else of the
map changes.

- Settings: the small cog under "People & Places" on the World Map, or Shift+Alt+M.
  With a controller: View on the World Map, then D-pad and A, B to close.
  The bottom hint bar shows the key.
- World Map rows: HD Map on/off, Day and Night Map, Shroud on the Map, Shroud Island
  Borders, Base Photo, Map Tips.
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
Use this same zip. Either copy it into the game folder as above, or add it to Kiln's library
with Add Mod. Kiln shows HD Map and Minimap as one row with "+ Kiln settings", and its
settings are under Kiln > Settings in the game. Kiln is optional: everything works without it.

The 8 pixels a meter download goes into Kiln's library the same way: add this zip first, then
HD-Map-8px. Kiln lists it as "Add-on for HD Map and Minimap", keeps it when you update the
map, and you can switch it on and off there. It needs Kiln 0.2.0-dev.33.39 (December 27)
or newer; older versions take files up to 512 MB only.

If you copied the mod into the game folder yourself, Kiln leaves that folder alone and says the
8 pixels a meter add-on was not placed. Copy hdworld_8px.pak into the game's greeneye\hd-map
folder by hand then. The map finds it there with or without Kiln.

Pick one of the two, not both. If the zip is in the game folder and also in Kiln's library,
Kiln loads the library copy and lists the game folder's as a second row, "Not loaded". To
clear that row, delete the folder kiln\mods\worst-map-hd from the game folder.


REMOVE
------
Delete the folders greeneye\hd-map and kiln\mods\worst-map-hd. Leave dbgcore.dll if you use
other Greeneye mods.
