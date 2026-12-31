import zipfile,pathlib
p=pathlib.Path
d=p("dist/AltFactor-2.0.6-RC6-x64")
for root,files,out in [(d,[x for x in d.rglob('*') if x.is_file() and '_worker-publish' not in x.parts],d.with_suffix('.6-RC6-x64.zip')),(p('one'),[p('one/AltFactor.auf'),p('one/README.md')],p('dist/AltFactor-AviUtlOne-Plugin-2.0.6-RC6-x86.zip'))]:
 with zipfile.ZipFile(out,'w',8,compresslevel=3) as z:
  for f in files:z.write(f,f.relative_to(root))
 with zipfile.ZipFile(out) as z:print(out,len(z.namelist()),z.testzip())

