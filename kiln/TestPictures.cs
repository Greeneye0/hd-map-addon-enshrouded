// Which pictures the settings entry hands to the map. Run by kiln/test.ps1; not part of the mod.
using System;
using System.IO;
namespace WorstMapHD;
static class TestPictures
{
    static int Main()
    {
        int bad = 0;
        string game = Path.Combine(Path.GetTempPath(),"hd-map-test-"+Guid.NewGuid().ToString("n")), file = Path.Combine(game,"kiln","profile.json");
        Directory.CreateDirectory(Path.Combine(game,"kiln"));
        void Check(string what, string profile, string expected)
        {
            if (profile.Length > 0) File.WriteAllText(file,profile);
            string got = HDMod.RunsFrom(game);
            bool ok = got == expected;
            if (!ok) bad++;
            Console.WriteLine((ok ? "PASS " : "FAIL ")+what+(ok ? "" : ": "+got));
        }
        string Mods(string path) => "{\"mods\":{\"kiln\":[],\"greeneye\":[{\"id\":\"find\",\"path\":\"C:\\\\x\"},{\"id\":\"hd-map\",\"version\":\"1.4.0\",\"path\":\""+path+"\"}]}}";
        Check("no profile file","","");
        Check("Kiln's Library, with a copy by hand in the game folder",Mods("C:\\\\Kiln\\\\library\\\\greeneye\\\\hd-map\\\\1.4.0+e6e8d5fa"),"C:\\Kiln\\library\\greeneye\\hd-map\\1.4.0+e6e8d5fa");
        Check("a path beside the profile file",Mods("../greeneye/hd-map"),Path.Combine(game,"greeneye","hd-map"));
        Check("the map is not in the profile","{\"mods\":{\"greeneye\":[]}}","");
        Check("a profile of another shape","[1,2]","");
        Check("half a file","{\"mods\":","");
        Directory.Delete(game,true);
        return bad;
    }
}
