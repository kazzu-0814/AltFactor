# COMPATIBILITY_REPORT　AltFactor 2.0.6 RC6

調査日 2026-12-31 JST 18時台。公式配布・更新履歴 https://spring-fragrance.mints.ne.jp/aviutl/ 、初代SDK https://spring-fragrance.mints.ne.jp/aviutl/aviutl_plugin_sdk.zip 、ExEdit2 SDK https://spring-fragrance.mints.ne.jp/aviutl/aviutl2_sdk.zip （2026-12-12）、公式ZIP https://spring-fragrance.mints.ne.jp/aviutl/aviutl2_v2.1.24.zip 。公式の専用不具合窓口は特定できず。外部送信なし。

初代1.10＋拡張編集0.92。隔離した320×240素材で、初代用プラグインのウィンドウを検出。最終x86ビルドでEXOを読込、再出力、別起動で再読込・再出力。両出力のSHA-256は19ab1985d278ce10d947b2c3dc007315212c90dbe411c9c78398971f16525bc9。Layer 1、1～30、ＭＳ ゴシック、48、太字、ab01ef。元ヘッダーはホストに依存。編集を挟む完全往復、メニューから実アプリ起動・素材連携、100回の実機往復はNOT TESTED。

ExEdit2 2.0.54と2.1.24は公式説明書のdataフォルダを用い隔離。両方でAUX2ロードログを確認。2.0.54での自動配置は不成立。2.1.24でD&Dを実行し、「字幕試験 RC6」がLayer 1で描画された。GUI同等の一括出力は30fps、0～59で2秒・60フレーム。旧RenderCaption直接出力は0～60で61フレーム。終端を含むので一括出力のExclusiveEndTimeを使う。画像はevidence/au-full.pngとrender61.png。実機からの再書出し、100回の往復、版ごとの全ABI照合はNOT TESTED。

付属履歴には中間点付きエイリアスの貼付失敗の修正記載がある。中間点素材はNOT TESTED。Rust SDK https://github.com/sevenc-nanashi/aviutl2-rs は更新追随の注意あり。依存は0.38.2。複数プラグイン時のCPU報告 https://github.com/sevenc-nanashi/aviutl2-rs/issues/46 は第三者情報で本製品での再現はNOT TESTED。併用問題は隔離環境で単体と比較する。

Windows 11の日本語・空白を含むパスを使用。Win10、英語OS、権限別、長いパス、OneDrive、USB、複数画面、倍率別はNOT TESTED。
