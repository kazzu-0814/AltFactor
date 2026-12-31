# BUG_HUNT_REPORT　AltFactor 2.0.6 RC6

2026-12-31、Windows 11 Home x64。RC5と独立コピーの全4596ファイルのSHA-256を照合。既存配布マニフェスト13件と原本の再走査も一致。記録は親のbaseline5.jsonとevidence/check5.log。作業はRC6で実施し、過去のdistとevidenceはpriorDistとpriorEvidenceへ退避。配布対象はdist直下のファイルだけ。

RC1はRC2比較記録から待機メモリ超過を確認。RC1単独報告は未確認。RC2の平均と最大の差、RC3のGPU自動判定と障害復帰、RC4の未署名と長時間動作、RC5の実機・MCP・書式再現性を再調査。参照はRC2-RELEASE-REPORT.md、RC3/dist/RC3-REPORT.md、reference4/RC4-REPORT.md、priorDistの各報告書。旧版全不具合の再現網羅はNOT TESTED。

C#はReleaseコンパイルと回帰試験、Pythonはcompileallとunittest、初代用C++はMSVC /analyzeを使用。C6262が3件、C6400が1件。32,768文字のバッファをvectorに移し、ファイル名はCompareStringOrdinalで比較。変換失敗を通知。再解析で4警告解消。障害再現がないためバグ数から除外。CS1668は環境変数LIBの存在しないFFmpegパス。全例外、ハンドル、デッドロック、長期リークの網羅解析はNOT TESTED。
