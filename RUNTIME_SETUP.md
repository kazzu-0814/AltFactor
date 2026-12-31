# Runtime setup

The current ATT runtime copy in this workspace is incomplete: its `python-env` has no usable `Scripts/python.exe`, and its `runtime/ffmpeg` does not contain `ffmpeg.exe` or `ffprobe.exe`. FAT refuses to sync an incomplete runtime.

To run FAT recognition, provide all of the following before running `sync-att-assets.ps1`:

- a valid Python 3.11 x64 virtual environment with faster-whisper requirements installed;
- `ffmpeg.exe` and `ffprobe.exe` in the ATT runtime `ffmpeg` directory, or an ATT runtime folder that already contains them;
- the ATT `python` source directory.

The FAT Core, App, Worker, and Rust plugin can be built and tested without these runtime assets. They are required only for an end-to-end media recognition run.
