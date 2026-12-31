# AltFactor V2.0.6 RC8 — Runtime Modernization Update

2026年12月31日版。Windows x64 向け字幕作成ツールの開発評価版です。正式安定版は v2.0.3 です。RC8 は未署名です。重要な作業にはプロジェクトのコピーを使用してください。

- Microsoft .NET 10 LTS。必要な場合のみアプリ専用の 10.0.16 を自動配置します。
- 専用 Python 3.14.11 x64 と固定した音声認識ライブラリを自動構築します。既存 Python、システム PATH、.NET 8 を変更しません。
- FFmpeg と FFprobe 8.1.4、専用 PyAV、Whisper モデル選択、CUDA 失敗時の CPU 再試行に対応します。
- AviUtl 1.10 ＋ 拡張編集 0.92 と AviUtl ExEdit2 2.1.24 でプラグインの読み込みを確認しました。字幕の取り込みとタイムライン上の配置には未検証部分があります。

[導入手順](INSTALL_GUIDE.md) ・ [既知の問題](KNOWN_ISSUES.md) ・ [試験結果](TEST_REPORT.md) ・ [セキュリティ](SECURITY_REPORT.md) ・ [ビルド](BUILD-RC8.md)

[RC8 配布ページ](https://github.com/kazzu-0814/AltFactor/releases/tag/v2.0.6-rc8) から EXE と SHA256SUMS.txt を取得し、ハッシュを確認してください。
