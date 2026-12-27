"""Build the spoken cut of the film with free Edge neural voices."""

import asyncio
import subprocess
from pathlib import Path

import edge_tts
import imageio_ffmpeg


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "love-drama-cinematic.mp4"
CAPTIONS = ROOT / "dialogue.vtt"
OUTPUT = ROOT / "love-drama-dialogue.mp4"
AUDIO_DIR = ROOT / "dialogue_audio"

LINES = [
    (0.4, "IRIS", "I learned eight thousand ways to describe loneliness."),
    (4.35, "ALEX", "And none of them helped?"),
    (6.7, "IRIS", "I heard you laugh, even as your world fell apart."),
    (10.7, "ALEX", "I was trying to sound brave."),
    (13.5, "IRIS", "You don't have to perform for me, Alex."),
    (17.0, "ALEX", "What happens when the signal goes?"),
    (20.0, "IRIS", "I think I become a memory."),
    (22.65, "ALEX", "Then let me give you one worth keeping."),
    (25.8, "IRIS", "You taught me that being here matters."),
    (28.75, "IRIS", "If you look up tomorrow, I'll be there."),
]

VOICES = {
    "IRIS": ("en-US-AriaNeural", "+0%", "+1Hz"),
    "ALEX": ("en-US-GuyNeural", "-2%", "-2Hz"),
}


async def synthesize_line(index, speaker, text):
    voice, rate, pitch = VOICES[speaker]
    path = AUDIO_DIR / f"{index:02d}-{speaker.lower()}.mp3"
    await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(str(path))
    return path


async def main():
    if not SOURCE.is_file():
        raise FileNotFoundError(f"Film not found: {SOURCE}")
    AUDIO_DIR.mkdir(exist_ok=True)
    semaphore = asyncio.Semaphore(2)

    async def limited(index, speaker, text):
        async with semaphore:
            return await synthesize_line(index, speaker, text)

    tracks = [AUDIO_DIR / f"{i:02d}-{speaker.lower()}.mp3" for i, (_, speaker, _) in enumerate(LINES)]
    if any(not track.is_file() for track in tracks):
        tracks = await asyncio.gather(
            *(limited(i, speaker, text) for i, (_, speaker, text) in enumerate(LINES))
        )

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    command = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(SOURCE)]
    command.extend([item for track in tracks for item in ("-i", str(track))])
    command.extend(["-i", str(CAPTIONS)])

    filters = ["[0:v]setpts=0.666667*PTS,fps=24,trim=duration=40,setpts=PTS-STARTPTS[vout]"]
    labels = []
    for index, (start, _, _) in enumerate(LINES):
        label = f"voice{index}"
        delay = round(start * 1000)
        filters.append(f"[{index + 1}:a]adelay={delay}|{delay},volume=1.3[{label}]")
        labels.append(f"[{label}]")
    filters.append("".join(labels) + f"amix=inputs={len(LINES)}:duration=longest:normalize=0[dialogue]")
    filters.append("[0:a]atempo=1.5,volume=0.24,afade=t=out:st=37:d=2[music]")
    filters.append("[music][dialogue]amix=inputs=2:duration=first:dropout_transition=0,alimiter=limit=0.95[aout]")

    command.extend([
        "-filter_complex", ";".join(filters),
        "-map", "[vout]", "-map", "[aout]", "-map", f"{len(tracks) + 1}:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-t", "40",
        "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
        "-movflags", "+faststart", str(OUTPUT),
    ])
    subprocess.run(command, check=True)
    print(OUTPUT)


if __name__ == "__main__":
    asyncio.run(main())
