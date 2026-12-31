# Third-party notices

This source archive omits SDK headers, runtimes, weights, compiled libraries and media. Project MIT terms do not relicense dependencies. Preserve upstream notices. Before binary distribution, inventory exact versions and transitive components, retain MIT and BSD texts and disclaimers, include Apache 2.0 license and applicable NOTICE and change notices, and check model terms separately.

[Python](https://docs.python.org/3/license.html) requires PSF and applicable bundled notices and a summary of changes to derivatives. Review [.NET runtime](https://github.com/dotnet/runtime/blob/main/LICENSE.TXT) MIT and third-party notices. [Whisper](https://github.com/openai/whisper) and faster-whisper use MIT. Check PyAV linked codecs separately. For the planned GPLv3 FFmpeg build provide matching corresponding source including build scripts under GPLv3 section 6. A generic homepage is insufficient. Binary clearance remains pending.

AltFactor V2.0.6 RC6 — Third-party notices
===========================================

This is an attribution index, not a replacement for the upstream license texts.
A public release must include the exact license texts and source/offer information
required by every binary actually bundled.

* .NET 8 runtime — Microsoft .NET license: https://dotnet.microsoft.com/
* Python 3.11 — Python Software Foundation License: https://www.python.org/psf/license/
* faster-whisper — MIT: https://github.com/SYSTRAN/faster-whisper
* CTranslate2 — MIT: https://github.com/OpenNMT/CTranslate2
* PyAV — BSD-3-Clause: https://github.com/PyAV-Org/PyAV
* NumPy — BSD-3-Clause: https://numpy.org/
* onnxruntime — MIT: https://github.com/microsoft/onnxruntime
* Hugging Face Hub — Apache-2.0: https://github.com/huggingface/huggingface_hub
* AviUtl2 Rust SDK crate — aviutl2 0.38.2, MIT.

FFmpeg
------
The Windows binaries staged by the release script are the locally verified
``8.1.1-essentials_build-www.gyan.dev`` build from Gyan.dev.  Their embedded
configuration includes ``--enable-gpl --enable-version3 --enable-static``.
Gyan.dev publishes its Windows builds as GPLv3 builds:
https://www.gyan.dev/ffmpeg/builds/

Accordingly, a binary installer that contains ffmpeg.exe or ffprobe.exe is
distributed under GPLv3 terms.  Before publishing that installer, the release
pipeline must include the GPLv3 license text and a durable link or offer for the
corresponding FFmpeg source and build configuration.  The precise command-line
configuration and SHA-256 values used for the staged binaries are recorded in
release/FFMPEG_PROVENANCE.md.  The FFmpeg licensing explanation is available at:
https://ffmpeg.org/legal.html

Whisper/Gemma model weights are not bundled. Model downloads are user initiated.
Codex and Claude CLIs are optional external tools and are not bundled.

Humanizer.Core 2.14.1, JsonSchema.Net 7.3.4, JsonPointer.Net 5.3.1, Json.More.Net 2.1.1
MIT License

Copyright (c) .NET Foundation and Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
