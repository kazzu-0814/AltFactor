from pathlib import Path
import shutil
for v in ['RC4','RC5','RC6']:
 root=Path('../'+v)
 dest=Path('evidence')/v
 shutil.copytree(root/'src',dest/'src',ignore=shutil.ignore_patterns('obj','bin'))
 shutil.copy(root/'Directory.Build.props',dest)
 def change(file,a,b):
  p=dest/'src'/file
  s=p.read_text('utf-8-sig')
  assert a in s
  p.write_text(s.replace(a,b),'utf8')
 change('AviUtl2FAT.Core/ApplicationDataPaths.cs','System.Environment.GetFolderPath(System.Environment.SpecialFolder.LocalApplicationData)','AppContext.BaseDirectory')
 change('AviUtl2FAT.App/Program.cs','ShowBrandMigrationNoticeIfNeeded();','''await Task.Delay(int.Parse(Environment.GetEnvironmentVariable("BENCH_MS")!));Close();''')
 change('AviUtl2FAT.App/Program.cs','var mainWindow = new FatWindow();','var mainWindow = new FatWindow{Left=-10000,Top=-10000,ShowInTaskbar=false,ShowActivated=false};')
 change('AviUtl2FAT.App/Program.cs','AltFactor.Main','AltFactor.Bench6')
 change('AviUtl2FAT.App/Host.cs','AltFactor.Host','AltFactor.BenchHost6')

