# RC8 試験記録 — 2026-12-31 JST

Windows 11 x64、SDK 10.0.405、Windows Desktop 10.0.16。従来の164件を残し4件を追加。計168件成功、失敗0件。

|項目|結果|確認範囲|
|---|---|---|
|Windows Release|PASS|App、Worker の win-x64 発行、ソリューションビルド|
|.NET|PASS|98/98。末尾改行なしの CRLF と LF の複数字幕を追加|
|Python|PASS|56＋14件。CUDA 途中失敗時の重複防止と CPU 失敗時の再試行抑止を追加|
|音声セットアップ|PASS|オンライン取得、Wheelhouse 指定、専用 Python 3.14.11、依存確認。日本語・空白パスを使用|
|修復と保護|PASS|改変された Python ZIP の拒否と旧実行ファイルの一致、CTranslate2 欠損を再構築|
|FFmpeg・FFprobe|PASS|9ファイル SHA-256、2秒 WAV、16 kHz モノラル変換、異常入力時の出力保護、BMP プレビュー|
|Whisper|PASS|tiny を固定リビジョンから取得し検証。4.64秒の合成英語音声を CPU int8 で認識。One 用処理でも一致|
|CUDA 不足時|PASS|cuBLAS 不足を実機で再現し、CPU int8 に切替。CUDA 実推論成功は NOT TESTED|
|One|PASS|AviUtl 1.10 のプロセスで AltFactor.auf と拡張編集 0.92 exedit.auf の読み込みを確認。EXO 保存は自動テスト|
|AviUtl2|PASS|2.1.24 の隔離環境で AviUtl2FAT.aux2 の読み込みを確認。字幕オブジェクト、スタイル、時刻の出力は自動テスト|
|待機時測定|PASS|RC7_RC8_BENCHMARK.md 参照|

## 適用範囲

配布 EXE を /Isolated=1 で実行。既存 v2.0.3 の登録情報とショートカットを変更しないため、レジストリ、アイコン、実設定の退避を無効にしています。更新試験は RC7 配布用ファイルをコピーした場所への上書きです。全試験は同一 PC 上の短時間確認です。

## NOT TESTED

- 8時間耐久、100往復、強制終了時の全子プロセス回収、モデル転送の実回線切断、全モデルの認識品質
- 両エディターのメニューからの本体起動、EXO の実読込、AviUtl2 の実タイムライン上での配置・装飾、旧 2.0.54 での再確認
- 完全にネットワークを遮断した OS、RC7 の実レジストリと実設定を含む更新、通常モードのショートカット、停電時のロールバック

## 最終 EXE の再検証

|項目|Offline 新規|標準版 RC7 ファイル更新|
|---|---|---|
|セットアップ終了コード|0 PASS|0 PASS|
|FAT 配布ファイル全件の SHA-256|PASS|PASS|
|専用 .NET 10.0.16 と RC8 ウィンドウ起動|PASS|PASS|
|Python、PyAV 8.1.4 バックエンド、Whisper tiny の CPU 再試行|PASS|PASS|
|削除終了コード、専用 Python・.NET・本体・FFmpeg の削除|0 PASS|0 PASS|

Windows Defender カスタム検査で両配布 EXE とバイナリ ZIP の脅威検出なし。チェックサムは SHA256SUMS.txt を参照。
