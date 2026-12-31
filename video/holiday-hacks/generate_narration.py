#!/usr/bin/env python3
"""Generate and mix the deterministic Holiday Hacks narration track."""

import argparse
import json
import os
import re
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent
AUDIO = ROOT / "audio"
SEGMENTS = AUDIO / "segments"
NARRATION = ROOT / "narration.md"
VOICE_ID = os.environ.get("ORBURA_NARRATION_VOICE", "fFAtoTPtP0TtMyhbR3L9")  # Amara — warm African-British professional
SCENE_STARTS = {"s1": 0.0, "s2": 13.0, "s3": 36.5, "s4": 60.0, "s5": 83.5, "s6": 104.0}
DURATION = 125.5


def load_key() -> str:
    env = Path("/Users/udingethe/Dev/products/orbura/.env")
    for line in env.read_text().splitlines():
        if line.startswith("ELEVENLABS_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("ELEVENLABS_API_KEY missing")


def sections() -> dict[str, str]:
    text = NARRATION.read_text()
    out = {}
    for match in re.finditer(r"^## (s\d) — [^\n]+\n\n(.+?)(?=\n\n## |\Z)", text, re.M | re.S):
        out[match.group(1)] = " ".join(match.group(2).split())
    if len(out) != 6:
        raise SystemExit(f"expected 6 narration sections, found {len(out)}")
    return out


def synthesize(key: str, scene: str, text: str, force: bool = False) -> Path:
    SEGMENTS.mkdir(parents=True, exist_ok=True)
    mp3 = SEGMENTS / f"{scene}.mp3"
    if mp3.exists() and not force:
        return mp3
    payload = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.48,
            "similarity_boost": 0.78,
            "style": 0.18,
            "use_speaker_boost": True,
        },
    }
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}?output_format=mp3_44100_128",
        data=json.dumps(payload).encode(),
        headers={"xi-api-key": key, "content-type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as response:
        mp3.write_bytes(response.read())
    return mp3


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)
    ], text=True).strip()
    return float(out)


def mix(segment_files: dict[str, Path]) -> Path:
    AUDIO.mkdir(exist_ok=True)
    wavs = []
    for scene, mp3 in sorted(segment_files.items()):
        wav = SEGMENTS / f"{scene}.wav"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(mp3), "-ac", "1", "-ar", "44100", str(wav)], check=True)
        wavs.append((scene, wav))

    inputs = []
    filters = ["anullsrc=r=44100:cl=mono:d={:.3f}[base]".format(DURATION)]
    mix_inputs = ["[base]"]
    for idx, (scene, wav) in enumerate(wavs, 1):
        inputs += ["-i", str(wav)]
        delay_ms = int((SCENE_STARTS[scene] + 0.65) * 1000)
        input_index = idx - 1
        filters.append(f"[{input_index}:a]adelay={delay_ms}:all=1[a{idx}]")
        mix_inputs.append(f"[a{idx}]")
    filters.append("".join(mix_inputs) + f"amix=inputs={len(mix_inputs)}:normalize=0,alimiter=limit=0.94,loudnorm=I=-17:TP=-1.5:LRA=8[out]")
    out = AUDIO / "film-mix.wav"
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(filters), "-map", "[out]", "-t", str(DURATION), "-ac", "1", "-ar", "44100", str(out)]
    subprocess.run(cmd, check=True)
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--only", choices=sorted(SCENE_STARTS))
    args = parser.parse_args()
    key = load_key()
    files = {}
    for scene, text in sections().items():
        force = args.force or args.only == scene
        if args.only and scene != args.only and not (SEGMENTS / f"{scene}.mp3").exists():
            raise SystemExit(f"missing existing segment for {scene}")
        path = synthesize(key, scene, text, force=force)
        files[scene] = path
        print(scene, f"{ffprobe_duration(path):.2f}s", text[:70])
    out = mix(files)
    print("mix", out, f"{ffprobe_duration(out):.2f}s")


if __name__ == "__main__":
    main()
