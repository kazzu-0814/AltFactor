# ROOT_CAUSE_ANALYSIS　AltFactor 2.0.6 RC6

**AF6-TYPE-0001**　64を採用。同名キーを上書きため、CheckKeysを差分とプリセット読込に適用。回帰試験は DuplicateStyle。

**AF6-TYPE-0002**　InvalidOperationException。列挙前の型検査なしため、Object以外を拒否。回帰試験は NonObjectStyle。

**AF6-AU2-0001**　最初だけを選択。初回一致で探索終了ため、効果の末尾まで重複検査。回帰試験は DuplicateText。

**AF6-AU2-0002**　自分の読込側が拒否する値を生成。改行だけを検査ため、NULを明示拒否。回帰試験は NullText。

**AF6-WHISPER-0001**　7200秒素材で26件の微小重複。浮動小数点演算の差ため、直前終端の4 ULP以内で正の長さを保てるときだけ開始を合わせる。回帰試験は test_boundary。

入力値は変更や書込より先に検査する。旧APIの終端は互換仕様のため変更せず、GUI経路とは区別する。プリセットも重複検査を共有。操作IDによる永続的な重複排除は未実装。
