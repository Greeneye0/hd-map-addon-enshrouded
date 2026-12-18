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
    [Comment("Use aerial photos on the world map and minimap. Requires The Worst Map Mod 1.3.73 or newer.")]
    [PreviewImage("previews/hd-map.png")]
    public bool UseHDMap { get; set; }
    [Comment("Shroud coverage on the HD map. Shared with Deshrouded while that mod is active.")]
    [PreviewImage("previews/map-shroud.png")]
    [Range(0,100,5,Unit="%")] public int MapShroud { get; set; } = 100;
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
    int requested, lastEnabled, lastShroud, lastNames, status;
    bool? displayed;
    long next;

    public override void OnLoad()
    {
        string dir = Path.GetFullPath(Context.Info.Directory);
        if (dir.Length >= 2040 || !File.Exists(Path.Combine(dir,"hdworld.pak")) ||
            !File.Exists(Path.Combine(dir,"hdzones.bin")))
            throw new InvalidDataException("Reinstall HD Map and Minimap with both image files.");
        config = Config.Register<HDSettings>(ConfigKind.Client);
        lastEnabled = config.Value.UseHDMap ? 1 : 0;
        lastShroud = config.Value.MapShroud;
        lastNames = config.Value.PlayerNameSize;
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
        int names = settings.PlayerNameSize;
        int snapshot = view.ReadInt32(4112);
        if (snapshot is >= 1 and <= 16) {
            if (names != lastNames) {
                lastNames = Math.Clamp((names+5)/10,0,15)*10;
                view.Write(4116,lastNames/10+1);
            } else if (view.ReadInt32(4116)==0) lastNames = (snapshot-1)*10;
            names = lastNames;
        }
        if (settings.UseHDMap != enabled || settings.MapShroud != shroud || settings.PlayerNameSize != names) {
            settings.PlayerNameSize = names;
            settings.UseHDMap = enabled;
            settings.MapShroud = shroud;
            settings.UseHDMap = enabled;
            settings.MapShroud = shroud;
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
