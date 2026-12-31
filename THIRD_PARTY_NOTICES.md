# AltFactor 2.0.6 RC8 同梱物と権利表示

FFmpeg / FFprobe 8.1.4 Copyright (c) 2000–2026 the FFmpeg developers.
https://ffmpeg.org/releases/ffmpeg-8.1.4.tar.xz を使用。LGPL 2.1 or later。GPL / nonfree 無効。システム PATH 変更なし。
FAT/runtime/ffmpeg にライセンス、対応ソース ffmpeg.tar.xz、設定・変更ファイル build-inputs.zip、配布版のバージョンと構成 ffmpeg.txt / ffprobe.txt を収録。
2026-12-31 AltFactor による変更は BMP と image2pipe の有効化。8.1.1 の configure と生成設定を継承し 8.1.4 ソースで更新ビルド。再構築時は MinGW-w64 UCRT x64 GCC 15.2、MSYS GNU Make 4.4.1、Git Bash でソース展開後に build-inputs.zip 内の configure を配置し ffmpeg.txt の引数で ./configure を実行、同 ZIP をソース直下に上書き展開して make。共有ライブラリの変更、デバッグ、再リンクは LGPL に従い可能。変更版を使う場合は manifest.json を更新する。無保証。
winpthreads は MinGW-w64 project。許諾文は winpthreads/COPYING。
.NET Desktop Runtime 10.0.16 x64 は Microsoft 公式配布 ZIP。オフライン版に原本を収録。https://dotnet.microsoft.com/en-us/download/dotnet/10.0
Humanizer、JsonSchema.Net、JsonPointer.Net、Json.More.Net、Rust依存の取得できたライセンスは FAT/licenses に収録。依存情報は SBOM.json を参照。
CPython 3.14.11 と Python Wheel はオフライン版に収録。標準版は pip を同梱。Systran モデルは別途取得。各配布元の条件を確認すること。AviUtl 本体、拡張編集、SDKヘッダーは配布対象外。

PyAV 18.1.1+altfactor8 は公式 Wheel の av.libs を上記 LGPL FFmpeg 8.1.4 とデバイス列挙なしの avdevice-62.dll に差し替え、拡張モジュールの参照 DLL 名と配布版番号を変更したもの。再構築手順はソース ZIP の BUILD-RC8.md と repack8.py を参照。元のバイナリの x264、x265 は収録しない。CPython と各 Wheel の権利表示は licenses/python.zip 参照。
