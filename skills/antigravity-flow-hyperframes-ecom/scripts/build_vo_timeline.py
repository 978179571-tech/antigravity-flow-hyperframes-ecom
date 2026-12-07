import argparse
import asyncio
import json
import subprocess
from pathlib import Path
import edge_tts


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        text=True,
    ).strip()
    return float(out)


async def build_timeline(
    shots: list[dict],
    out_dir: Path,
    voice: str,
    rate: str,
    fw_model: str,
    trim_silence: bool = True,
):
    audio_dir = out_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    timeline = []
    cursor = 0.0
    concat_parts = []

    for s in shots:
        sid = s["id"]
        mp3_path = audio_dir / f"{sid}.mp3"
        wav_path = audio_dir / f"{sid}.wav"
        pad = float(s.get("pad_after", 0.20))

        comm = edge_tts.Communicate(s["tts"], voice=voice, rate=rate)
        boundaries = []
        with open(mp3_path, "wb") as f:
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
                elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                    boundaries.append({
                        "type": chunk["type"],
                        "offset_s": round(chunk["offset"] / 1e7, 4),
                        "duration_s": round(chunk["duration"] / 1e7, 4),
                        "text": chunk["text"],
                    })

        raw_dur = ffprobe_duration(mp3_path)
        af_parts = []
        if trim_silence:
            af_parts.append(
                "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-45dB,"
                "areverse,silenceremove=start_periods=1:start_duration=0.02:start_threshold=-45dB,areverse"
            )
        if pad > 0:
            af_parts.append(f"apad=pad_dur={pad}")
        af_filter = ",".join(af_parts) if af_parts else "anull"

        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(mp3_path),
                "-af", af_filter,
                "-ar", "48000", "-ac", "2", str(wav_path),
            ],
            check=True,
        )
        slot_dur = round(ffprobe_duration(wav_path), 3)

        timeline.append({
            "id": sid,
            "engine": s.get("engine", "flow"),
            "tts": s["tts"],
            "display": s.get("display", s["tts"]),
            "start": round(cursor, 3),
            "speech_duration": round(raw_dur, 3),
            "duration": slot_dur,
            "end": round(cursor + slot_dur, 3),
            "wav": str(wav_path),
            "edge_boundaries": boundaries,
        })
        cursor += slot_dur
        concat_parts.append(wav_path)

    list_file = audio_dir / "concat.txt"
    list_file.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in concat_parts),
        encoding="utf-8",
    )
    master_wav = audio_dir / "master_vo.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(list_file), "-c", "copy", str(master_wav)],
        check=True,
    )

    words_fw = []
    fw_status = "skipped"
    if fw_model and fw_model.lower() != "none":
        try:
            from faster_whisper import WhisperModel
            model = WhisperModel(fw_model, device="cpu", compute_type="int8")
            segments, _ = model.transcribe(str(master_wav), language="zh", word_timestamps=True)
            for seg in segments:
                if seg.words:
                    for w in seg.words:
                        words_fw.append({
                            "word": w.word.strip(),
                            "start": round(w.start, 3),
                            "end": round(w.end, 3),
                        })
            fw_status = f"ok ({len(words_fw)} words)"
        except Exception as e:
            fw_status = f"fallback ({e})"

    out_meta = {
        "voice": voice,
        "rate": rate,
        "trim_silence": trim_silence,
        "total_duration": round(cursor, 3),
        "master_wav": str(master_wav),
        "faster_whisper_status": fw_status,
        "shots": timeline,
        "faster_whisper_words": words_fw,
    }
    meta_path = out_dir / "timeline_vo.json"
    meta_path.write_text(json.dumps(out_meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"TOTAL_DURATION={round(cursor, 3)}s | FW={fw_status} | META={meta_path}")
    for t in timeline:
        print(f"  {t['id']} [{t['engine']:11s}] {t['start']:6.3f}s -> {t['end']:6.3f}s (dur={t['duration']:5.3f}s)")


def main():
    ap = argparse.ArgumentParser(description="Build edge-tts VO + faster-whisper word timeline.")
    ap.add_argument("--shots", required=True, help="Path to JSON array of shots [{id, engine, tts, display, pad_after}]")
    ap.add_argument("--out-dir", required=True, help="Output working directory")
    ap.add_argument("--voice", default="zh-CN-XiaoxiaoNeural", help="edge-tts voice name")
    ap.add_argument("--rate", default="+10%", help="edge-tts speaking rate (e.g. +0%%, +10%%)")
    ap.add_argument("--fw-model", default="small", help="faster-whisper model size or 'none'")
    ap.add_argument("--no-trim-silence", action="store_true", help="Disable FFmpeg leading/trailing silence trim per shot")
    args = ap.parse_args()

    shots = json.loads(Path(args.shots).read_text(encoding="utf-8"))
    asyncio.run(
        build_timeline(
            shots,
            Path(args.out_dir),
            args.voice,
            args.rate,
            args.fw_model,
            trim_silence=not args.no_trim_silence,
        )
    )


if __name__ == "__main__":
    main()
