# AltFactor V2.0.6 RC6

[日本語](README.md) · [Known issues](KNOWN_ISSUES.md) · [Decision](RELEASE_DECISION.md)

Unsigned source preview for Windows x64. Stable release remains on hold. Use a separate profile and copies of projects.

Build with the .NET 8 Desktop SDK, Rust and MSVC x86. Supply the original AviUtl SDK filter.h as described in [Build](BUILD-RC6.md). Run build-one.cmd and dotnet build -c Release. For AviUtl 1.10 with ExEdit 0.92, put AltFactor.auf beside aviutl.exe, select the app in the plugin settings and import exported EXO in ExEdit. For AviUtl2, copy the built AviUtl2FAT directory into the user data Plugin directory and restart. To uninstall, close the host and remove only the files you added. Back up shared drafts first.

Configure 64-bit Python, faster-whisper, NumPy, FFmpeg and a local CTranslate2 small model via ALTFACTOR_MODEL. RTX 4060 was tested. Edit caption text and timing, then apply font and style presets to selected rows or all captions. Some effects are preview-only. [MCP](MCP.md) uses a local stdio worker with a per-session key for style queries and locally confirmed edits. Keep the key private. External reconnect and prolonged operation remain unverified.
