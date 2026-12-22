using System;
using System.IO;
using System.IO.MemoryMappedFiles;
using System.Text;
using System.Threading;
using Kiln;

namespace WorstMapHD;

#pragma warning disable KILNX033 // Optional Kiln units and previews
public sealed class HDSettings
{
    [Comment("Use aerial photos on the world map and minimap.")]
    [PreviewImage("previews/hd-map.png")]
    public bool UseHDMap { get; set; }
    [Comment("Shroud coverage on the HD map. Shared with Deshrouded while that mod is active.")]
    [PreviewImage("previews/map-shroud.png")]
    [Range(0,100,5,Unit="%")] public int MapShroud { get; set; } = 100;
    [Comment("Switch the HD map to its night pictures from the game's nightfall until dawn, and back to the day pictures in the morning. The minimap follows. With it on, a base photo is taken twice in one go, at noon and at midnight, so your bases show their own lights at night; a base that has only a day photo is darkened to match. Off by default: the map stays on the day pictures. Needs Use HD Map on.")]
    [PreviewImage("previews/day-night-map.png")]
    public bool DayNightMap { get; set; }
    [Comment("Show the key hints along the bottom of the world map. Turn it off for a clear view of the map. Every key and button keeps working while the hints are hidden. On by default.")]
    [PreviewImage("previews/map-tips.png")]
    public bool MapTips { get; set; } = true;
    [Comment("Scale other players’ names on the map and minimap. Set to 0% to hide names and keep their arrows.")]
    [Range(0,150,10,Unit="%")] public int PlayerNameSize { get; set; } = 100;
}
#pragma warning restore KILNX033

public sealed class HDMod : Mod
{
    MemoryMappedFile? file;
    MemoryMappedViewAccessor view = null!;
    ModConfig<HDSettings> config = null!;
    MenuEntry? button;
    int requested, lastEnabled, lastShroud, lastNight, lastNames, lastTips, status;
    bool? displayed;
    long next;

    public override void OnLoad()
    {
        // The pictures: beside this file (a Kiln library install), else where the zip puts them in the game folder
        // (since 1.2.0 this folder holds the settings only; 1.2.0's copy refused to load without them here).
        string dir = "";
        string game = Path.GetDirectoryName(Environment.ProcessPath) ?? "";
        foreach (string where in new[] { Path.GetFullPath(Context.Info.Directory), Path.Combine(game,"greeneye","unlock-map-markers"),
                                         Path.Combine(game,"greeneye","hd-map") })
            if (dir.Length == 0 && where.Length < 2036 && File.Exists(Path.Combine(where,"hdworld.pak")) &&
                File.Exists(Path.Combine(where,"hdzones.bin"))) dir = where;
        if (dir.Length == 0) throw new InvalidDataException("Reinstall HD Map and Minimap with both image files.");
        config = Config.Register<HDSettings>(ConfigKind.Client);
        lastEnabled = config.Value.UseHDMap ? 1 : 0;
        lastShroud = config.Value.MapShroud;
        lastNight = config.Value.DayNightMap ? 1 : 0;
        lastNames = config.Value.PlayerNameSize;
        lastTips = config.Value.MapTips ? 1 : 0;
        file = MemoryMappedFile.CreateNew(@"Local\WorstMap.HD.1." + Environment.ProcessId,4120);
        view = file.CreateViewAccessor();
        var bytes = Encoding.Unicode.GetBytes(dir + "\0");
        view.WriteArray(24,bytes,0,bytes.Length);
        view.Write(0,0x48444D31);
        Context.Tick.Pre += Tick;
    }

    void ShowButton(bool enabled)
    {
        if (displayed == enabled) return;
        string text = enabled ? "Disable HD Map" : "Enable HD Map";
        Action click = () => Interlocked.Exchange(ref requested, enabled ? 1 : 2);
        if (button == null) button = Ui.Menus.Add(MenuLocation.PauseMenu,text,click);
        else {
            button.OnClick = click;
            button.Text = text;
        }
        displayed = enabled;
    }

    // Import native preferences first. A player edit wins over the snapshot.
    int Sync(int offset, int value, ref int last)
    {
        if (value != last) {
            view.Write(offset+8,value+1);
            last = value;
        } else if (view.ReadInt32(offset+8)==0) last = view.ReadInt32(offset);
        return last;
    }

    void Tick(in TickInfo tick)
    {
        long now = Environment.TickCount64;
        if (now < next) return;
        next = now+150;
        int ready = view.ReadInt32(4);
        if (status != ready) {
            status = ready;
            if (ready == 1) Log.Info("HD Map connected to The Worst Map Mod.");
            else Log.Warn("HD Map data unavailable. Check the image pack and restart after changing packs.");
        }
        if (ready != 1) return;
        var settings = config.Value;
        int action = Interlocked.Exchange(ref requested,0);
        int want = action == 0 ? (settings.UseHDMap ? 1 : 0) : action-1;
        bool enabled = Sync(8,want,ref lastEnabled) == 1;
        // Deshrouded can supply whole percentages between the map slider's
        // five-point steps. Only snap an edit, never the snapshot we just read.
        int requestedShroud = settings.MapShroud;
        if (requestedShroud != lastShroud)
            requestedShroud = Math.Clamp((requestedShroud+2)/5,0,20)*5;
        int shroud = Sync(12,requestedShroud,ref lastShroud);
        // Day and Night Map: word 4104 is 0 from a map build that does not have it (then the row does nothing)
        bool night = settings.DayNightMap;
        int nightState = view.ReadInt32(4104);
        if (nightState != 0) {
            int wantNight = night ? 1 : 0;
            if (wantNight != lastNight) {
                view.Write(4108,wantNight+1);
                lastNight = wantNight;
            } else if (view.ReadInt32(4108)==0) lastNight = nightState-1;
            night = lastNight == 1;
        }
        // Map Tips: word 4096 is 0 from a build that does not have it (then the row does nothing)
        bool tips = settings.MapTips;
        int tipsState = view.ReadInt32(4096);
        if (tipsState != 0) {
            int wantTips = tips ? 1 : 0;
            if (wantTips != lastTips) {
                view.Write(4100,wantTips+1);
                lastTips = wantTips;
            } else if (view.ReadInt32(4100)==0) lastTips = tipsState-1;
            tips = lastTips == 1;
        }
        int names = settings.PlayerNameSize;
        int snapshot = view.ReadInt32(4112);
        if (snapshot is >= 1 and <= 16) {
            if (names != lastNames) {
                lastNames = Math.Clamp((names+5)/10,0,15)*10;
                view.Write(4116,lastNames/10+1);
            } else if (view.ReadInt32(4116)==0) lastNames = (snapshot-1)*10;
            names = lastNames;
        }
        if (settings.UseHDMap != enabled || settings.MapShroud != shroud || settings.DayNightMap != night || settings.MapTips != tips || settings.PlayerNameSize != names) {
            settings.PlayerNameSize = names;
            settings.UseHDMap = enabled;
            settings.MapShroud = shroud;
            settings.DayNightMap = night;
            settings.MapTips = tips;
            config.Save();
        }
        if (view.ReadInt32(16)==0) ShowButton(view.ReadInt32(8)!=0);
    }

    public override void OnUnload()
    {
        Context.Tick.Pre -= Tick;
        button?.Dispose();
        view?.Dispose();
        file?.Dispose();
    }
}
