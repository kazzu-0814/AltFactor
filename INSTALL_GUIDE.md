# AltFactor V2.0.6 RC8 導入ガイド

Windows x64 開発評価版。未署名です。作業中のプロジェクトを保存し、AviUtl、AviUtl2、AltFactor を終了してください。設定とプロジェクトは別フォルダーにも保管してください。配布元と SHA256SUMS.txt を確認し、PowerShell の Get-FileHash で照合してください。

## 選び方

- 標準版 EXE は必要に応じて Microsoft から .NET 10、python.org から Python、PyPI から Wheel を取得します。音声認識は標準で選択されています。
- Offline EXE は上記すべてを同梱し、モデルを none にするとネット接続なしで本体、両プラグイン、FFmpeg、音声認識環境まで導入できます。証明書チェーン、端末ポリシー、VC++ x64 の状況により追加の準備が必要です。Python 公式通常版 EXE も同梱し、実際の展開には公式埋め込み版を使います。
- x64 ZIP は dotnet 同梱です。書込可能な専用フォルダーへ全展開し FAT/AviUtl2FAT.App.exe を起動してください。音声認識には FAT/runtime/speech.ps1 をオンラインで実行してください。AviUtl2 へは Plugin 配下の専用サブフォルダーに FAT と AviUtl2FAT.aux2 を並べます。
- One x86 ZIP はプラグイン単体です。AltFactor.auf を aviutl.exe と同じ場所に置き、設定から x64 本体を指定してください。

## セットアップ

1. EXE を通常権限で起動します。AviUtl One はカスタムで one を追加し、aviutl.exe のある場所を選びます。AviUtl2 は Plugin の親設定を確認します。既存の AviUtl2FAT または AviUtl2-AltFactor を自動選択します。両方ある場合は後者が優先されます。
2. Whisper は none、tiny、base、small から選びます。モデル初回取得には Hugging Face への接続が必要です。手元に検証済みのモデルがあれば FAT/runtime/models/tiny 等にモデル一式を配置します。モデルが揃えば CPU 認識、字幕編集、EXO と .object 出力はローカルで動作します。外部 AI と新しいモデルの取得には通信が必要です。
3. GPU は任意です。NVIDIA ドライバーと対応する CUDA、cuDNN が必要です。初期化できない場合は CPU int8 を選択してください。空き容量は 2.5 GB 以上にモデル分を加えてください。
4. One では EXO を保存し拡張編集に読み込みます。AviUtl2 では出力した .object をタイムライン先頭へ配置し、開始位置とレイヤーを確認してください。

## 更新・修復・削除

同じ場所に再セットアップすると専用 Python を作り直します。処理中は終了せず、失敗時は %TEMP% の AltFactor-speech.log と AltFactor-dotnet.log を確認してください。終了コード 8 は音声またはモデルの準備失敗です。本体が残るため再実行してください。独自の python-runtime は退避が必要です。旧 python-env は保持します。共有 .NET 8 と既存 Python、PATH は変更しません。

Windows のインストール済みアプリから削除します。設定、モデル、旧環境は残ることがあります。ZIP 版は必要な設定やモデルを保管したうえで、展開したファイルのみを取り除いてください。
