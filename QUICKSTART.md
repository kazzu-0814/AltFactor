# AltFactor — Quick Start

1. Run `AltFactor-Setup-2.0.6-RC3-x64.exe` and select the existing AviUtl2 Plugin folder.
2. In AviUtl2 choose **編集 → プラグイン → AltFactor → AltFactor を開く**.
3. Choose a video/audio file and click **字幕を作成**.
4. When a Whisper model is required, use **AIモデル管理** and explicitly download it.
5. Edit text directly. Drag-select text in an edit cell, then choose **選択字幕を分解**. Use `Ctrl + click` and **選択字幕を統合** to merge rows.
6. Use **AviUtl2へ出力** to create editable `.object` data.

While recognition is running, **字幕を作成** changes to **停止**. Stopping keeps existing captions.

AviUtl2 の一括 .object 出力で先頭の空白を保持する場合、プロジェクトと同じ FPS を指定し、タイムラインの先頭へドロップしてください。最初の字幕まで空白があるときは透明な位置合わせ用オブジェクトが1フレーム入ります。

