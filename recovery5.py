from pathlib import Path
import shutil,subprocess as sp,os
dest=Path("evidence/recovery")
shutil.copytree("src",dest/"src",ignore=shutil.ignore_patterns("obj","bin"))
shutil.copy("Directory.Build.props",dest)
exec(open("bench5.py",encoding="utf8").read().split(" def change")[1].split(" change('AviUtl2FAT.App/Program.cs','Show")[0].replace("(file,a,b):","def change(file,a,b):",1).replace("\n change(","\nchange("))
change("AviUtl2FAT.App/Program.cs","AltFactor.Main","AltFactor.Isolated5")
change("AviUtl2FAT.App/Host.cs","AltFactor.Host","AltFactor.Isolated5")
change("AviUtl2FAT.App/Program.cs","var mainWindow = new FatWindow();","var mainWindow=new FatWindow{Left=-10000,Top=-10000,ShowInTaskbar=false,ShowActivated=false};")
change("AviUtl2FAT.App/Program.cs","ShowBrandMigrationNoticeIfNeeded();",'''if(Environment.GetEnvironmentVariable("PHASE")=="save"){
                try{await RunLowAsync("test","out","ja",CancellationToken.None);}
                catch(IOException e)when(e.Message.Contains("37")){File.WriteAllText("python-exit.txt","37");}
                Load([new FATCaption("a",0,1,"","復元テスト"){Typeface=new("Meiryo",Size:71)}]);
                await Task.Delay(33500);
                Environment.Exit(77);
            }''')
change("AviUtl2FAT.App/Program.cs","await PromptDraftRecoveryAsync();",'''await PromptDraftRecoveryAsync();
            if(_captions.Count==1&&_captions[0].Text=="復元テスト"&&_captions[0].ToCaption().Typeface?.Size==71)File.WriteAllText("restored.txt","OK");
            Close();''')
p=dest/"src/AviUtl2FAT.App/Program.cs"
s=p.read_text("utf8")
s=s.replace(next(l for l in s.splitlines() if "前回の作業の自動保存があります" in l),"")
p.write_text(s,"utf8")
work=dest/"src/AviUtl2FAT.App"
sp.run(["dotnet","build",work,"-c","Release"],check=True)
out=(work/"bin/Release/net8.0-windows").resolve()
fake=out/"runtime/python/one_worker.py"
fake.parent.mkdir(parents=True,exist_ok=True)
fake.write_text("import os;os._exit(37)")
for phase,expected in [("save",77),("restore",0)]:
 proc=sp.run([out/"AviUtl2FAT.App.exe"],cwd=out,env=dict(os.environ,PHASE=phase),timeout=52)
 print(phase,proc.returncode,flush=True)
 assert proc.returncode==expected
assert (out/"restored.txt").read_text()=="OK" and (out/"python-exit.txt").read_text()=="37"
print("PASS")
