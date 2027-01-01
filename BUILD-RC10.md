# RC10 ビルド

Windows x64、PowerShell 7、Python 3.14、Inno Setup 6.7.3、MSVC 2022、Windows SDK、Rust を使用。ソースの親に公式 SDK 10.0.405 win-x64 ZIP を SDK10 として展開し、作業ルートに空の evidence、work、dist を作成。配布 ZIP の FAT とプラグインを work/payload に置き、FAT/dotnet は別途 work/verified に分けます。RC7 のネイティブバイナリを継続使用しています。再生成には公式 filter.h を evidence/aviutl_plugin_sdk に置き build-one.cmd を実行し、cargo build --release --locked --manifest-path plugin/Cargo.toml で生成した DLL を AviUtl2FAT.aux2 として配置します。

1. build10.ps1 でテストを実施し、stage10.ps1 の dotnet publish 部分で App、Worker を発行（保全用フォルダーのコピー処理は開発環境専用）。runtime/python をテスト・キャッシュを除いて FAT/runtime/python に同期。release の speech.ps1、pins.json、locked.txt を FAT/runtime へコピー。両 Wheel は配布 ZIP から利用可能です。
2. release/core.json と desktop.json の URL から work/core.zip と work/desktop.zip を取得。各 SHA512 を照合。Python 3.14.11 の公式 amd64 EXE と embed-amd64 ZIP を work/bundle に配置し pins.json と照合。pip download --only-binary=:all: --no-deps --require-hashes --find-links work/payload/FAT/runtime -r release/locked.txt -d work/bundle/wheels で取得。専用 av Wheel は FAT/runtime のみに置きます。
3. python prepare.py で backup.iss を更新し compile10.ps1 で両 EXE を生成。検証は隔離した Windows ユーザーで行ってください。

## FFmpeg と PyAV の再構築

THIRD_PARTY_NOTICES.md と THIRD_PARTY_LICENSES.zip 内 ffmpeg/ を参照。FFmpeg 8.1.4 のソースと生成設定を展開し make 後、同じソースルートから次のコマンドでデバイスなしの共有ライブラリを追加します。

    gcc -shared -O2 -s -I. -Icompat/stdbit -D_ISOC11_SOURCE -D_FILE_OFFSET_BITS=64 -D_LARGEFILE_SOURCE -DWIN32_LEAN_AND_MEAN -D_POSIX_C_SOURCE=200112 -D_XOPEN_SOURCE=600 -DPIC libavdevice/alldevices.c libavdevice/avdevice.c libavdevice/utils.c libavdevice/version.c -Llibavformat -Llibavcodec -Llibavutil -lavformat -lavcodec -lavutil -o ../avdevice-62.dll

work/avdevice-62.dll と work/payload/FAT/runtime/ffmpeg の DLL 一式を用意。wheel を導入し、公式 av 18.1.1 cp311-abi3 win_amd64 Wheel を一時的に work/bundle/wheels に置き python repack8.py を実行。生成した専用 Wheel を FAT/runtime に配置し、元の Wheel は配布対象から除外してください。変更時は locked.txt の SHA-256 と FFmpeg の manifest.json を更新してください。パッケージの日時によって再生成時のバイト列は異なります。

