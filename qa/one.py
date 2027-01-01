from pathlib import Path
root=Path("work/host tests").resolve()
ini=root/"aviutl110/aviutl.ini"
ini.write_bytes(ini.read_bytes().replace(b"\\RC9-dev\\",b"\\RC10\\"))
a=Path("integrate5.py").read_text().split("key=r")[0].replace("evidence/aviutl110","work/host tests/aviutl110")
a="\n".join(x for x in a.splitlines() if not x.startswith("app="))
b=Path("exocheck5.py").read_text().split("for msg")[0].split("\n",1)[1]
d=Path("verifyexo5.py").read_text().split("\n",1)[1].replace("字幕 テスト.exo","input.exo").replace("再出力.exo","first.exo")
exec(a+"\n"+b+d)
if (root/"first.exo").exists():exec(b+d.replace("input.exo","first.exo").replace("1038,'first.exo'","1038,'second.exo'"))
