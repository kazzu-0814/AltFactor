# セキュリティ確認 2026-12-31

## 供給元と整合性

- SDK 10.0.405 と .NET 10.0.16 は [Microsoft 公式メタデータ](https://builds.dotnet.microsoft.com/dotnet/release-metadata/10.0/releases.json) と SHA-512 を照合。ランタイムは公式 ZIP を検証し、展開後に hostfxr、coreclr、PresentationFramework の Microsoft Authenticode 署名を検証。失敗時は本体ファイルの更新前に中断します。
- [CPython の保守状況](https://devguide.python.org/versions/) に基づき、セキュリティ修正のみの 3.12 に代わり [公式 3.14.11 x64](https://www.python.org/ftp/python/3.14.11/) を採用。公式 EXE と埋め込み版の python.exe で Python Software Foundation の署名を確認。埋め込み版と pip は SHA-256 を固定します。
- pip を含む25件の元 Wheel は PyPI 各版の SHA-256 と一致し、照会時の撤回されていない脆弱性情報は0件。PyAV は同じ元 Wheel から別途専用版を作成し、その SHA-256 を固定しています。全依存を --require-hashes で検証します。
- dotnet list package --vulnerable --include-transitive で4プロジェクトとも該当なし。RustSec 全件、GPU ドライバーと全ネイティブ依存の網羅的 CVE 監査は NOT TESTED。検出なしは安全性の保証ではありません。
- FFmpeg 8.1.4 と FFprobe は -L で LGPL、構成で GPL と nonfree 有効化なし。専用 PyAV は同じ共有 DLL 群を利用します。対応ソース、設定、ライセンスを THIRD_PARTY_LICENSES.zip に収録。詳細は THIRD_PARTY_NOTICES.md と BUILD-RC8.md を参照してください。
- RC7 は36,235ファイルをコピー・再照合し一致。RC8 の配布 ZIP を展開検査し、SBOM のファイルハッシュを再照合。開発ユーザー名の埋め込みを検出して PathMap で修正しました。
- 両セットアップは未署名です。Windows の保護機能を有効にし、配布ページと SHA256SUMS.txt を確認してください。チェックサム単体では発行者を証明できません。
- Microsoft Defender カスタム検査で配布用 EXE とバイナリ ZIP に脅威検出なし。
