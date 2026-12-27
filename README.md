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

## Render lip-sync in Colab

Open [`colab_lipsync.ipynb`](https://colab.research.google.com/github/princebelieve/drama/blob/main/colab_lipsync.ipynb), choose a GPU runtime when one is available, then run the cells from top to bottom. The notebook downloads SadTalker into the temporary Colab VM, animates both character portraits from their timed dialogue tracks, and downloads `love-drama-talking.mp4`. The edit uses one full-screen speaker shot at a time and cuts back to the existing story images during short reaction beats.

This uses Colab's free notebook compute when available, not Google AI API credits. Colab may limit or withhold a free GPU, and the first run downloads about 1 GB of model files. The notebook uses SadTalker's 256px model.

If the GitHub-to-Colab link cannot access a private repository, use Colab's **Upload notebook** button to open this file, then upload the repository ZIP when the first project-clone cell asks for it.

## Project files

- `index.html`, `movie.css`: film page
- `assets/`: character references and storyboard images
- `dialogue_audio/`, `dialogue.vtt`: spoken lines and English captions
- `love-drama-dialogue.mp4`: finished spoken cut
- `make_film.py`, `render_dialogue_film.py`: render scripts
- `love-drama-cinematic.mp4`, `love-drama.mp4`: earlier cuts
- `colab_lipsync.ipynb`: free-GPU talking-face render workflow
