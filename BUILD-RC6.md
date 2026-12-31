# AltFactor V2.0.6 RC6 ソースビルド
Windows x64、PowerShell 7、.NET 8 Windows Desktop 対応 SDK、Visual Studio 2022 Community (MSVC x86、Windows SDK 10.0.26100.0)、Rust、Inno Setup 6、Python を使用。SDKの版やVSのエディションが異なる場合は build-one.cmd のパスを合わせてください。

1. 初代公式配布 https://spring-fragrance.mints.ne.jp/aviutl/ の aviutl_plugin_sdk.zip を取得して evidence/aviutl_plugin_sdk/filter.h の配置で展開します。AviUtl2用は plugin/Cargo.toml と Cargo.lock で別に管理します。
2. FFmpeg バイナリは release/FFMPEG_PROVENANCE.md に従い runtime/ffmpeg に配置します。RC6 ポータブル版の Plugin/AviUtl2FAT/FAT/runtime/ffmpeg も利用できます。ソースZIPにはSDK、モデル、実行バイナリを含めていません。
3. .\build-one.cmd で one/AltFactor.auf を作成します。dotnet build -c Release を実行し、Pythonの依存関係を準備して .\tests.ps1 を実行します。
4. .\package-v1.0.ps1 -BuildInstaller -SkipPortableArchive の後に python -X utf8 pack4.py を実行します。配布物の出力先は dist です。署名なしの検証候補です。セキュリティ設定は変更しないでください。
5. .\scan.ps1 でSHA-256照合、署名状態確認、Defenderスキャンを行います。今回の検証環境では既存のLIB環境変数の無効パスによるCS1668警告がありました。

ソースZIP生成は python -X utf8 source6.py。ベンチ用には兄弟ディレクトリRC4とRC5を用意してください。検証スクリプトは隔離環境専用です。
公開用ソースZIPは git archive --format=zip で公開コミットから生成します。source6.py は内部検証用の旧手順です。
