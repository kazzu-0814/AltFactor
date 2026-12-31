from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
names='source6.py bench6.py bench6.ps1 soak6.ps1 gpu120.py analyze6.cmd BUILD-RC6.md BUG_TRACKER.md BUG_HUNT_REPORT.md ROOT_CAUSE_ANALYSIS.md SECURITY_REPORT.md REGRESSION_TEST_REPORT.md RC4-RC5-RC6.md RELEASE_DECISION.md bench5.ps1 bench5.py recovery5.py faults5.py client5.ps1 trial5.ps1 trial3.ps1 verifyexo5.py reread5.py exocheck5.py integrate5.py evidence/fixture5/Program.cs evidence/fixture5/fixture.csproj AviUtl2FAT.sln Directory.Build.props BUILD-RC5.md STABILITY_REPORT.md TYPOGRAPHY_REPORT.md PERFORMANCE_REPORT.md COMPATIBILITY_REPORT.md RC4-RC5.md README.md LICENSE QUICKSTART.md THIRD_PARTY_NOTICES.txt CHANGELOG.md MCP.md README-204.md RUNTIME_SETUP.md RELEASE_CHECKLIST.md ARCHITECTURE.md IPC.md tests.ps1 scan.ps1 build-one.cmd package-v1.0.ps1 pack4.py adapter4.py source4.py voice.ps1 baseline4.py run4.py service4.py cpu4.py performance4.py monitor4.ps1 score.py client4.ps1 memory4.ps1 integrate4.py compare4.py metrics3.py gputest.py'.split()
files=[Path(n) for n in names]
for folder in 'src plugin bridge one runtime/python python tests config release'.split():
 for p in Path(folder).rglob('*'):
  if p.name=="baseline.py" or not p.is_file() or any(x in p.parts for x in ('bin','obj','target','__pycache__','.venv')):continue
  if p.suffix.lower() in ('.pyc','.dll','.exe','.auf','.pdb') or p.name.startswith('Trial'):continue
  files.append(p)
with ZipFile('dist/AltFactor-Source-2.0.6-RC6.zip','w',ZIP_DEFLATED) as z:
 for p in files:z.write(p)
with ZipFile('dist/AltFactor-Source-2.0.6-RC6.zip') as z:print(len(z.namelist()),z.testzip())



