from PIL import Image, ImageDraw, ImageFont, ImageFilter
import imageio_ffmpeg
import numpy as np
import subprocess
import math
import os
import wave

W, H, FPS = 1280, 720, 24
DURATION = 60
FRAMES = W * H

def font(size, bold=False):
    paths = [
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\cambria.ttf",
    ]
    if bold:
        paths.insert(0, r"C:\Windows\Fonts\seguisb.ttf")
    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

TITLE_FONT = font(74)
SMALL_FONT = font(25)
TAG_FONT = font(18)

SCENES = [
    (0, 7, "WHEN THE SKY", "LEARNS YOUR NAME", "01 / 8 PM"),
    (7, 14, "She waited", "for a signal.", "02 / ALEX"),
    (14, 21, "He looked up", "and answered.", "03 / AT THE WINDOW"),
    (21, 28, "Two distant voices", "found the same silence.", "04 / CONNECTION"),
    (28, 35, "The city went quiet.", "The sky did not.", "05 / MIDNIGHT"),
    (35, 42, "For one impossible minute,", "they existed together.", "06 / TOGETHER"),
    (42, 49, "No goodbye.", "Only a promise.", "07 / DAWN"),
    (49, 60, "SOME LOVE STORIES", "ARRIVE FROM EVERYWHERE", "THE END"),
]

def lerp(a, b, t):
    return int(a + (b - a) * t)

def ease(t):
    return t * t * (3 - 2 * t)

def make_frame(t):
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    x = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    horizon = 0.62
    top = np.array([18, 23, 27])
    bottom = np.array([89, 67, 58])
    tt = np.clip(y / horizon, 0, 1)
    rgb = top[None, None, :] * (1 - tt[:, :, None]) + bottom[None, None, :] * tt[:, :, None]
    rgb = np.repeat(rgb, W, axis=1)

    glow = np.exp(-(((x - 0.76) / 0.24) ** 2 + ((y - 0.22) / 0.28) ** 2) * 2)
    rgb[:, :, 0] += glow * 28
    rgb[:, :, 1] += glow * 20
    rgb[:, :, 2] += glow * 14

    img = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)), "RGB")
    draw = ImageDraw.Draw(img)

    scene_index = next(i for i, s in enumerate(SCENES) if s[0] <= t < s[1])
    start, end, line1, line2, tag = SCENES[scene_index]
    scene_t = (t - start) / (end - start)

    stars = [(83, 92), (151, 154), (236, 78), (319, 128), (409, 56),
             (512, 112), (603, 82), (711, 155), (827, 69), (944, 126),
             (1082, 79), (1191, 171), (1021, 218), (355, 205), (615, 250)]
    for i, (sx, sy) in enumerate(stars):
        phase = (math.sin(t * 1.2 + i * 1.7) + 1) / 2
        r = 1 + int(phase * 1.5)
        draw.ellipse((sx-r, sy-r, sx+r, sy+r), fill=(230, 220, 194))

    moon_x = lerp(880, 980, ease(min(scene_t * 1.3, 1)))
    moon_y = lerp(180, 135, ease(min(scene_t * 1.3, 1)))
    draw.ellipse((moon_x-54, moon_y-54, moon_x+54, moon_y+54),
                 fill=(232, 215, 188))
    draw.ellipse((moon_x-33, moon_y-42, moon_x+70, moon_y+66),
                 fill=(98, 73, 62))

    ground_y = 500
    draw.rectangle((0, ground_y, W, H), fill=(14, 18, 20))
    draw.polygon([(0, 500), (W, 470), (W, 560), (0, 540)], fill=(23, 27, 29))

    window_y = 410
    pane = Image.new("RGBA", (250, 260), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pane)
    pd.rounded_rectangle((20, 10, 230, 250), radius=4,
                         outline=(205, 190, 165, 160), width=3)
    pd.line((125, 10, 125, 250), fill=(205, 190, 165, 130), width=3)
    pd.line((20, 130, 230, 130), fill=(205, 190, 165, 130), width=3)
    glow = Image.new("RGBA", pane.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((45, 35, 205, 195), fill=(207, 104, 87, 24))
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    img = img.convert("RGBA")
    img.alpha_composite(glow, (790, window_y-20))
    img.alpha_composite(pane, (790, window_y))
    draw = ImageDraw.Draw(img)

    if scene_index >= 1:
        ax = lerp(855, 865, ease(scene_t))
        head_r = 31
        draw.ellipse((ax-head_r, 405-head_r, ax+head_r, 405+head_r),
                     fill=(18, 20, 21, 255))
        draw.polygon([(ax-33, 430), (ax+38, 430), (ax+66, 500), (ax-62, 500)],
                     fill=(18, 20, 21, 255))

    if scene_index >= 3:
        draw.ellipse((335, 325, 403, 393), fill=(222, 193, 155, 255))
        draw.line((369, 350, 369, 470), fill=(222, 193, 155, 255), width=12)
        for angle in (-0.8, 0.8):
            ex = 369 + math.sin(angle) * 58
            ey = 408 + math.cos(angle) * 20
            draw.line((369, 405, ex, ey), fill=(222, 193, 155, 255), width=9)

    fade = min(1, scene_t / 0.12)
    fade *= min(1, (1 - scene_t) / 0.12)
    fade = max(0.0, fade)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, int(95 * (1 - fade))))
    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)

    draw.text((86, 84), tag, font=TAG_FONT, fill=(232, 224, 207, 220))
    draw.line((86, 119, 220, 119), fill=(220, 118, 91, 220), width=2)

    y0 = 535
    draw.text((86, y0), line1, font=TITLE_FONT,
              fill=(242, 236, 224, 255), stroke_width=1,
              stroke_fill=(242, 236, 224, 255))
    box = draw.textbbox((86, y0), line1, font=TITLE_FONT)
    draw.text((86, box[3] + 3), line2, font=TITLE_FONT,
              fill=(242, 236, 224, 255), stroke_width=1,
              stroke_fill=(242, 236, 224, 255))

    bar_y = 681
    draw.rectangle((86, bar_y, 1194, bar_y + 2), fill=(235, 225, 205, 35))
    progress = (t + 1) / (DURATION + 1)
    draw.rectangle((86, bar_y, 86 + int(1108 * progress), bar_y + 2),
                   fill=(210, 145, 112, 220))
    return img.convert("RGB")

def create_audio(path):
    sample_rate = 44100
    frames = int(DURATION * sample_rate)
    rng = np.random.default_rng(7)
    noise = rng.normal(0, 1, frames)
    kernel = np.ones(12) / 12
    noise = np.convolve(noise, kernel, mode="same")
    t = np.arange(frames) / sample_rate
    chord = (
        np.sin(2 * np.pi * 110 * t) * 0.20 +
        np.sin(2 * np.pi * 164.81 * t) * 0.12 +
        np.sin(2 * np.pi * 220 * t) * 0.09 +
        noise * 0.018
    )
    envelope = np.sin(np.pi * np.clip(t / DURATION, 0, 1)) ** 0.55
    audio = np.clip(chord * envelope, -1, 1)
    pcm = (audio * 32767).astype("<i2").tobytes()
    with wave.open(path, "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        output.writeframes(pcm)

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    video_path = "love-drama.mp4"
    audio_path = "_ambient.wav"
    create_audio(audio_path)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    process = subprocess.Popen([
        ffmpeg, "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-", "-i", audio_path,
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart", video_path
    ], stdin=subprocess.PIPE)

    for frame_number in range(DURATION * FPS):
        t = frame_number / FPS
        frame = make_frame(t)
        process.stdin.write(frame.tobytes())
    process.stdin.close()
    process.wait()
    os.remove(audio_path)
    print(os.path.abspath(video_path))

if __name__ == "__main__":
    main()
