# セキュリティ監査報告書　RC10
2027年1月1日 JST。判定は HOLD。Critical・High の未解決件数は未確定。未署名。Defender の対象検出記録0件は安全性の証明にはならない。

## 依存関係と既知の問題
|対象|確認結果|残る範囲|
|---|---|---|
|.NET 10.0.16 x64|[CVE-2026-128145](https://github.com/dotnet/runtime/security/advisories/GHSA-jhxf-6qff-p2jg) は JSON／CBOR 検証の高負荷に関する High。10.0.0～10.0.15 に影響し、同梱版は修正版。セットアップの既存環境検出下限も16|既存環境での自動選択全パターン|
|NuGet|推移依存込み4プロジェクトの公開情報照合で既知の脆弱性報告なし。packages.lock.json 生成|実行時使用経路の全件判定|
|[Python 3.14.11](https://www.python.org/downloads/release/python-31411/)・faster-whisper 1.2.1・CTranslate2 4.9.5|専用埋め込み版、25行のバージョン・SHA-256固定。pip-audit で照合できたものは既知の報告なし|標準ライブラリとネイティブ依存の全CVE照合|
|PyAV 18.1.1+altfactor8|専用ホイール。実行時 av.ffmpeg_version_info は 8.1.4。PyPIに同一版がなくスキップ|独自変更とバイナリの個別監査|
|[FFmpeg](https://ffmpeg.org/security.html) 8.1.4|[CVE-2026-125201](https://access.redhat.com/security/cve/cve-2026-125201) は Vulkan AV1 デコード経路。配布済み ffmpeg -hwaccels の列挙は空|PyAV経由の全デコーダーと外部入力に対する網羅判定|
|CUDA|検証用 CUDA Runtime 12.9.79、cuBLAS 12.9.2.10、cuDNN 9.29.0.40。配布対象外|NVIDIAドライバーを含む個別監査未完|
|Rust／インストーラー|cargo audit 78件。pin-project-lite 0.2.17 は取り下げ警告。Inno Setup 6、PowerShell スクリプトを使用|取り下げ理由の確定、インストーラーと関連ライブラリの全照合|

## 通信・入力・復旧
- 配布設定で確認した通信先は builds.dotnet.microsoft.com、www.python.org、PyPI とファイル配信先、モデル取得の Hugging Face。外部AIは各クライアントに依存。実通信の完全な列挙、リダイレクトと失効時の挙動は未確認。
- .NET ZIPはSHA-512と主要DLLの発行者署名、専用Pythonはアーカイブハッシュと発行者署名、ホイールはハッシュ固定。モデル削除は解決後の親とリンクを確認。再解析ポイント差し替えやすべての競合を網羅していない。
- MCPは同一ユーザーの名前付きパイプを使用。壊れたUTF-8の拒否と再接続、JSON異常、重複した履歴要求、適用済みrevisionの再送を確認。全メソッド・再接続をまたぐ一意性は保証しない。GPU再試行はエラーコードか例外型のみ。配布対象88ファイルで代表的な鍵パターン一致なし。実認証情報を使った障害時ログは未監査。
- EXOとobject出力の一時ファイルはGUID付き。キャンセル後の既存ファイル保持を試験。電源断、OS全体の停止は未試験。
- SBOM.json は CycloneDX 1.5。前版の依存一覧を基にファイルハッシュを再計算。QA用GPU依存を optional と明記。全ビルドツールとネイティブ推移依存を網羅していない。THIRD-PARTY-NOTICES、ライセンスZIP、FFmpegソース同梱を確認。全OSS条件の最終判定は未完。
- 証跡は qa/nuget10.log、pip10.log、cargo10.log、checkinstall.log、scanFinal10.log、signFinal10.log、gpuFinal10.log に保存。配布用EXE・ZIPを含む out10 を Defender で検査した。検査後に追加した報告書は対象外。
