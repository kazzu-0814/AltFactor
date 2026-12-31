from pathlib import Path
import re
p=Path('work/payload')
lines=[]
for f in (p/'FAT').rglob('*'):
 if f.is_file():
  pre="if WizardIsComponentSelected('media') then " if 'ffmpeg' in f.parts else ''
  lines.append(pre+"RememberFile(GetFatPluginDirectory('')+'\\%s');"%f.relative_to(p))
Path('release/backup.iss').write_text('\n'.join(lines),'utf-8-sig')
s=Path('release/RC8.iss').read_text('utf-8-sig')
s=s.replace('D63C1F27-3B64-4D1E-8C5F-6D908BDBA100','F7841E11-CA36-49FA-BAE9-B1750BBDF177').replace('SetupLogging=yes','SetupLogging=yes\nCreateUninstallRegKey=no\nUsePreviousAppDir=no\nUsePreviousSetupType=no').replace('OutputDir=..\\dist','OutputDir=..\\work')
s=re.sub(r'(?s)\[Icons\].*?\[Tasks\]','[Tasks]',s)
s=re.sub(r'(?s)\[Registry\].*?\[Files\]','[Files]',s)
s=s.replace("D := ExpandConstant('{localappdata}\\')+Name", "D := AddBackslash(WizardDirValue)+Name")
s=s.split('    ReplaceLegacyShortcut(')[0]+'    PostComplete := True;'+s.split('    PostComplete := True;')[1]
Path('release/test.iss').write_text(s,'utf-8-sig')
