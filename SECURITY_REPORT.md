# SECURITY_REPORT　AltFactor 2.0.6 RC6

dotnet list package --vulnerable --include-transitiveで4プロジェクトとも該当なし。Rust、Python、FFmpeg依存の全件監査はNOT TESTED。署名なし。既存のセキュリティ設定は変更しないこと。設定を共有するためユーザープロファイルを分けて評価する。

合成2行の独立ブリッジでCodex終了0だがUNAVAILABLE、Claude Code終了1で401。両者ともFAIL。外部AI相互レビューはNOT TESTED。ローカルの権限・再接続試験とは区別する。API実課金、再試行時の重複請求、認証障害復帰はNOT TESTED。
