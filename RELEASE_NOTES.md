# AltFactor V2.0.6 RC6 — Stability & Typography Update

**未署名・ソース限定の開発評価版。正式版は HOLD。** EXE、インストーラー、プラグインの配布は保留中です。

初代AviUtlとAviUtl2の字幕編集に対応。Stability Engineでは自動保存と診断ログをRC6用に分離し、Typography Engineではフォント・文字スタイルの変更と書式検査を強化しました。Whisperの隣接字幕の境界時刻を補正し、不具合5件とC++静的解析警告4件を解消しました。

- 自動試験164/164。既知の未解決Critical・Highは各0件。
- 初代1.10＋拡張編集0.92で認識とEXO再入出力、AviUtl2 2.1.24で認識・配置・描画を確認。2.0.54では自動配置に失敗。
- RTX 4060でWhisperを確認。別の短時間待機測定では無素材のアプリ単体で平均104.56 MiB（15標本）。長期安定性を示す値ではありません。

最終版8時間耐久、編集を挟む実機各100往復、障害復旧、配布インストーラー更新、外部MCP再接続、AMD・Intel GPUは未確認です。

## English

**Unsigned source-only preview. Stable decision remains HOLD.** No executable, installer or compiled plugin is distributed.

AltFactor supports caption editing on original AviUtl and AviUtl2. The Stability Engine isolates RC6 autosave and diagnostics. The Typography Engine improves font and style editing and validation. Whisper caption boundaries are corrected. Five bugs were fixed and four C++ static analysis warnings resolved.

All 164 automated tests passed. No known open Critical or High bugs. Detection and EXO round trips were observed on AviUtl 1.10 with ExEdit 0.92. AviUtl2 2.1.24 loaded the plugin and placed and rendered captions. Automatic placement failed on 2.0.54. Whisper was tested on RTX 4060. A separate short idle run averaged 104.56 MiB across 15 samples without media.

The final eight-hour soak, 100 edited round trips per host, recovery, installer upgrades, external MCP reconnect and AMD/Intel GPU operation remain unverified. These results do not guarantee sustained stability.
