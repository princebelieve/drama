# When the Sky Learns Your Name

A short, AI-assisted drama built from cinematic stills, an original score, and spoken character dialogue.

## Play the film

Open `index.html` through a local web server so the MP4 and caption track load correctly. For example:

```powershell
python -m http.server 8000
```

Then open `http://localhost:8000`.

The finished 40-second cut is `love-drama-dialogue.mp4`. It includes Alex and Iris's voices and English captions. The characters are still images; this cut does not include generated lip-sync.

## Rebuild

Use Python 3.12 and install the packages in `requirements.txt`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

`make_film.py` creates the cinematic still-image film from the images in `assets/`.

`render_dialogue_film.py` makes the spoken cut from that film, `dialogue.vtt`, and the ten MP3 files in `dialogue_audio/`. If a dialogue MP3 is missing, the script regenerates the dialogue with Edge neural voices, which requires an internet connection.

## Project files

- `index.html`, `movie.css`: film page
- `assets/`: character references and storyboard images
- `dialogue_audio/`, `dialogue.vtt`: spoken lines and English captions
- `love-drama-dialogue.mp4`: finished spoken cut
- `make_film.py`, `render_dialogue_film.py`: render scripts
- `love-drama-cinematic.mp4`, `love-drama.mp4`: earlier cuts
