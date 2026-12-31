using AviUtl2FAT.Core;
new OneAdapter(new(1920,1080,30,1,1,48,80)).Export("evidence/字幕 テスト.exo",[new FATCaption("a",0,1,"","字幕試験"){Typeface=new("ＭＳ ゴシック",Bold:true,Color:"ab01ef")}]);
System.IO.File.WriteAllText("evidence/rc6.object",AviUtl2ObjectTemplate.CreateStandard().RenderCaption(new FATCaption("1",0,2,"","字幕試験 RC6"){Typeface=new("ＭＳ ゴシック",Size:96,X:0,Y:0)},30,AviUtl2TextStyle.Default));
await new AviUtl2MultiObjectExporter(AviUtl2ObjectTemplate.CreateStandard(),AviUtl2TextStyle.Default).ExportAsync("evidence/app.object",new[]{new FATCaption("1",0,2,"","字幕試験 RC6"){Typeface=new("ＭＳ ゴシック",Size:96,X:0,Y:0)}},30,new AviUtl2MultiObjectExportOptions(AviUtl2LayerPlacementMode.Auto,ExclusiveEndTime:true,PreserveLeadingGap:true),System.Threading.CancellationToken.None);
