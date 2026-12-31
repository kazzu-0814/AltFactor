# REGRESSION_TEST_REPORT　AltFactor 2.0.6 RC6

Release .NET 96/96、runtime/python 54/54、python 14/14、計164/164。既存157件は維持。追加はRc6Tests.csの6件とtest_rc6.pyの1件。red.log、red2.log、timing-red.logに修正前失敗を記録。最終テストはtests.log、runtime.log、extra.log。既存McpTests.Reconnectはローカル試験。

固定シード206で128反復の重複JSON、NULを含む.object、長すぎるEXO字幕と出力保護。100回の.objectレンダー・解析・再書込照合、EXOは100回の生成・独立した本文復号とフレーム照合。初代用アダプタは出力専用で、汎用EXO入力パーサーのファジングはNOT TESTED。これらをホスト往復に計上していない。
