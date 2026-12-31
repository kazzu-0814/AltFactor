"""Bounded CPU recognition. Each committed JSON fragment owns a half-open time range."""
import hashlib
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile



def repeated_decode(text):
    """Detect short loops covering most of a dense Whisper segment."""
    compact = "".join(text.split())
    if len(compact) < 48:
        return False
    return any(len(m.group()) * 2 >= len(compact)
               for m in re.finditer(r"(.{1,12})\1{7,}", compact))


def retry_loops(worker, audio, begin, rows, language):
    """One independent decode per flagged interval. Keep the original timing."""
    for row in rows:
        if not repeated_decode(row["text"]):
            continue
        first = max(0, round((row["start"] - begin) * 16000))
        last = min(len(audio), round((row["end"] - begin) * 16000))
        if not 8000 <= last - first <= 30 * 16000:
            continue
        segments, _ = worker.transcribe(
            audio[first:last], language=None if language == "auto" else language,
            condition_on_previous_text=False, temperature=0, word_timestamps=True,
            vad_filter=False)
        candidate = "".join(s.text for s in segments).strip()
        if candidate and not repeated_decode(candidate):
            row["text"] = candidate


def recover_gaps(worker, audio, begin, rows, language, offset, end):
    """Recheck uncovered regions independently. Keep all existing timestamps."""
    import numpy as np
    if not rows:
        # An entire empty minute is common in silent media. Check energy first.
        if not len(audio) or np.max(np.abs(audio)) < 0.005:
            return
    cursor = offset
    additions = []
    for row in [*rows, {"start": end, "end": end}]:
        stop = row["start"]
        if stop - cursor >= 6:
            # Balanced windows keep the last part large enough for speech detection.
            count = int(np.ceil((stop - cursor) / 15))
            width = (stop - cursor) / count
            for i in range(count):
                left = cursor + width * i
                right = min(stop, left + width)
                clip = audio[round((left - begin)*16000):round((right - begin)*16000)]
                # Do not feed just the tail of a boundary syllable back to Whisper.
                interior = clip[6400:-6400]
                if not len(interior) or np.max(np.abs(interior)) < 0.005:
                    continue
                segments, _ = worker.transcribe(
                    clip, language=None if language == "auto" else language,
                    condition_on_previous_text=False, temperature=0, vad_filter=True,
                    word_timestamps=True)
                position = left
                for seg in segments:
                    start = max(position, left + seg.start)
                    finish = min(right, left + seg.end)
                    text = seg.text.strip()
                    if (finish > start and text and not repeated_decode(text)
                            and seg.avg_logprob >= -1 and seg.no_speech_prob < 0.6):
                        additions.append(dict(start=start, end=finish, text=text))
                        position = finish
        cursor = max(cursor, row["end"])
    if additions:
        rows.extend(additions)
        rows.sort(key=lambda r: r["start"])


def run(source, output, language):
    output.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        draft = Path(temp) / "output.json"
        recognize(source, draft, language)
        draft.replace(output)


def recognize(source, output, language):
    if sys.maxsize <= 2**32:
        raise RuntimeError("Python x64 が必要です")
    runtime = Path(__file__).resolve().parents[1]
    model = Path(os.getenv("ALTFACTOR_MODEL", Path(os.environ["LOCALAPPDATA"]) / "AviUtl2ATT/runtime/models/small"))
    from att_engine.compute import select
    mode = os.getenv("ALTFACTOR_MODE","standard")
    device, precision, index = select(model,os.getenv("ALTFACTOR_BACKEND","auto"),
        int(os.getenv("ALTFACTOR_GPU","-1")),mode,lambda msg: print("Whisper "+msg,flush=True))
    binary = model / "model.bin"
    key = repr((source.resolve(), source.stat().st_size, source.stat().st_mtime_ns,
                binary.resolve(), binary.stat().st_mtime_ns, language, 5, mode, device, precision, index))
    cache = Path(tempfile.gettempdir()) / "AltFactor-One" / hashlib.sha256(key.encode()).hexdigest()
    cache.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(exist_ok=True, parents=True)
    folder = runtime / "ffmpeg"
    manifest = json.loads((folder / "manifest.json").read_text("utf-8-sig"))
    if not {"ffmpeg.exe", "ffprobe.exe"} <= manifest.keys():
        raise ValueError("FFmpeg manifest incomplete")
    for name, expected in manifest.items():
        with (folder / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest().upper() != expected.upper():
                raise ValueError(f"FFmpeg integrity error: {name}")
    duration = float(subprocess.check_output([folder / "ffprobe.exe", "-v", "error", "-show_entries",
                     "format=duration", "-of", "csv=p=0", source], timeout=90))
    if not 0 < duration < float("inf"):
        raise ValueError("素材の長さが不明です")
    worker = None
    offset = 0
    with output.open("w", encoding="utf8") as out:
        out.write('[')
        first = True
        while offset < duration:
            part = cache / f"{offset}.json"
            end = min(duration, offset + 60)
            saved = None
            if part.exists():
                try:
                    if part.stat().st_size > 4194304:
                        raise ValueError()
                    saved = json.loads(part.read_text(encoding="utf8"))
                    if not isinstance(saved, list) or not all(
                        isinstance(r, dict) and set(r) == {"start","end","text"} and
                        isinstance(r["text"], str) and r["text"].strip() and
                        offset <= r["start"] < r["end"] <= end for r in saved):
                        raise ValueError()
                except (ValueError, TypeError, RecursionError, FileNotFoundError):
                    saved = None
            if saved is None:
                if worker is None:
                    from faster_whisper import WhisperModel
                    worker = WhisperModel(str(model), device=device, device_index=index, compute_type=precision,
                                          cpu_threads=2, num_workers=1, local_files_only=True)
                    print(f"Whisper {device} {precision} 読込済み", flush=True)
                import numpy as np
                begin = max(0, offset - 3)
                pcm = subprocess.check_output([folder / "ffmpeg.exe", "-nostdin", "-v", "error",
                      "-ss", str(begin), "-i", source, "-t", str(end + 3 - begin),
                      "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], timeout=180)
                audio = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768
                segments, _ = worker.transcribe(audio, language=None if language == "auto" else language,
                                                word_timestamps=True, vad_filter=True, beam_size={"fast":1,"quality":8}.get(mode,5),
                                                condition_on_previous_text=False, temperature=0)
                rows = []
                for segment in segments:
                    words = [w for w in segment.words or [] if offset <= begin+(w.start+w.end)/2 < end]
                    if words:
                        a, b = max(offset, begin+words[0].start), min(end, begin+words[-1].end)
                        text = "".join(w.word for w in words).strip()
                        if b > a and text:
                            rows.append(dict(start=a, end=b, text=text))
                retry_loops(worker, audio, begin, rows, language)
                recover_gaps(worker, audio, begin, rows, language, offset, end)
                del audio, pcm, segments
                with tempfile.TemporaryDirectory(dir=cache) as staging:
                    tmp = Path(staging) / "part.json"
                    tmp.write_text(json.dumps(rows, allow_nan=False), encoding="utf8")
                    tmp.replace(part)
                saved = rows
            for row in saved:
                if not first:
                    out.write(",")
                first = False
                json.dump(row, out, allow_nan=False)
            print(f"{int(100*end/duration)}% {end:.1f} / {duration:.1f} 秒", flush=True)
            offset += 60
        if first:
            raise ValueError("音声を検出できませんでした")
        out.write("]")
    for part in cache.glob("*.json"):
        part.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    sys.stderr.reconfigure(encoding="utf8")
    try:
        run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
    except Exception as exc:
        if os.getenv("ALTFACTOR_BACKEND") != "cpu" and type(exc).__name__ in ("RuntimeError","MemoryError"):
            print(f"Whisper {type(exc).__name__} → CPU 再試行",flush=True)
            os.environ["ALTFACTOR_BACKEND"]="cpu"
            exc.__traceback__ = None
            import gc
            gc.collect()
            run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
            sys.exit(0)
        sys.exit(f"音声処理失敗 {type(exc).__name__}。音声・モデル・空き容量を確認してください (同じ素材・設定で再開可能)")



