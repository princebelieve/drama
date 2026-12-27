import math
import os
import subprocess
import wave

import imageio_ffmpeg
import numpy as np


FPS = 24
SHOT_SECONDS = 6
WIDTH, HEIGHT = 1280, 720
SHOTS = [
    "01-exterior-rain.webp",
    "02-alex-alone.webp",
    "03-first-video-call.webp",
    "04-alex-smiles.webp",
    "05-the-bad-news.webp",
    "06-alex-hesitates.webp",
    "07-recording-the-voice.webp",
    "08-iris-goodbye.webp",
    "09-after-the-reset.webp",
    "10-a-new-beginning.webp",
]


def create_score(path):
    sample_rate = 44100
    duration = len(SHOTS) * SHOT_SECONDS
    sample_count = sample_rate * duration
    time = np.arange(sample_count, dtype=np.float64) / sample_rate
    audio = np.zeros(sample_count, dtype=np.float64)

    chord_progression = [
        (146.83, 174.61, 220.00, 261.63),
        (130.81, 164.81, 196.00, 261.63),
        (174.61, 220.00, 261.63, 349.23),
        (146.83, 196.00, 220.00, 293.66),
    ]
    for index, chord in enumerate(chord_progression):
        start = index * 15
        local_time = time - start
        active = (local_time >= 0) & (local_time < 15)
        t = local_time[active]
        fade_in = np.clip(t / 1.8, 0, 1)
        fade_out = np.clip((15 - t) / 1.8, 0, 1)
        envelope = np.minimum(fade_in, fade_out)
        pad = np.zeros_like(t)
        for note_index, frequency in enumerate(chord):
            phase = note_index * 0.73
            pad += np.sin(2 * math.pi * frequency * t + phase) * 0.22
            pad += np.sin(2 * math.pi * frequency * 1.003 * t + phase) * 0.08
        audio[active] += pad * envelope * 0.075

    melody = [392.00, 349.23, 329.63, 293.66, 349.23, 392.00,
              440.00, 392.00, 349.23, 293.66, 261.63, 293.66]
    for index, frequency in enumerate(melody):
        start = 1.5 + index * 4.7
        length = 2.4
        active = (time >= start) & (time < start + length)
        t = time[active] - start
        envelope = (1 - np.exp(-t * 12)) * np.exp(-t * 2.0)
        tone = np.sin(2 * math.pi * frequency * t)
        tone += 0.23 * np.sin(2 * math.pi * frequency * 2 * t)
        audio[active] += tone * envelope * 0.075

    fade = np.minimum(np.clip(time / 2, 0, 1), np.clip((duration - time) / 2, 0, 1))
    audio *= fade
    peak = max(float(np.max(np.abs(audio))), 1e-9)
    audio = np.clip(audio / peak * 0.72, -1, 1)
    stereo = np.column_stack((audio, np.roll(audio, 330)))
    pcm = (stereo * 32767).astype("<i2").tobytes()

    with wave.open(path, "wb") as output:
        output.setnchannels(2)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        output.writeframes(pcm)


def main():
    project_dir = os.path.dirname(os.path.abspath(__file__))
    assets_dir = os.path.join(project_dir, "assets")
    output_path = os.path.join(project_dir, "love-drama-cinematic.mp4")
    score_path = os.path.join(project_dir, "_film-score.wav")

    missing = [name for name in SHOTS if not os.path.isfile(os.path.join(assets_dir, name))]
    if missing:
        raise FileNotFoundError("Missing storyboard images: " + ", ".join(missing))

    create_score(score_path)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    command = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error"]
    for name in SHOTS:
        command.extend([
            "-loop", "1",
            "-framerate", str(FPS),
            "-t", str(SHOT_SECONDS),
            "-i", os.path.join(assets_dir, name),
        ])
    command.extend(["-i", score_path])

    filters = []
    clip_labels = []
    frame_count = FPS * SHOT_SECONDS
    for index in range(len(SHOTS)):
        zoom = "1.0+0.035*on/143" if index % 2 == 0 else "1.035-0.035*on/143"
        filters.append(
            f"[{index}:v]"
            f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
            f"crop={WIDTH}:{HEIGHT},"
            f"zoompan=z='{zoom}':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d=1:s={WIDTH}x{HEIGHT}:fps={FPS},"
            f"trim=duration={SHOT_SECONDS},setpts=PTS-STARTPTS,"
            f"format=yuv420p[v{index}]"
        )
        clip_labels.append(f"[v{index}]")
    filters.append(
        "".join(clip_labels)
        + f"concat=n={len(SHOTS)}:v=1:a=0[vout]"
    )
    command.extend([
        "-filter_complex", ";".join(filters),
        "-map", "[vout]",
        "-map", f"{len(SHOTS)}:a",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-t", str(len(SHOTS) * SHOT_SECONDS),
        "-movflags", "+faststart",
        "-metadata", "title=When the Sky Learns Your Name",
        output_path,
    ])

    try:
        subprocess.run(command, check=True)
    finally:
        if os.path.exists(score_path):
            os.remove(score_path)
    print(output_path)


if __name__ == "__main__":
    main()
