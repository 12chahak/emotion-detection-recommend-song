# AI Voice Emotion Detector

Detect emotions from speech using a pretrained HuggingFace model (`superb/hubert-large-superb-er`).

## Features
- CLI to classify emotions from an audio file
- Automatic mood-based song recommendations (Hollywood + Bollywood sections)
- Spotify previews for emotion-matched tracks (via Streamlit)
- Windows-friendly microphone recorder to capture WAV
- Streamlit UI for quick uploads and visualization

## Setup

1) Create a virtual environment (recommended):

```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
```

2) Install dependencies:

```bash
pip install -r requirements.txt
```

## Where to Put Audio Files

- **`recordings/`** - Put audio files you've recorded or want to analyze here
- **`audio_samples/`** - Put test/sample audio files here
- **Any location** - You can analyze audio from anywhere on your computer by providing the full path

## Quick Start

### 1) Classify an audio file

Put your audio file anywhere (e.g., in `audio_samples/` or `recordings/`), then run:

```bash
python -m src.detect_emotion audio_samples/your_audio.wav --top_k 5 --songs 3 --song-region both
```

Or use the full path:
```bash
python -m src.detect_emotion "C:\Users\YourName\Downloads\speech.wav" --top_k 5 --songs 3 --song-region bollywood
```

### 2) Record with your microphone (Windows)

This will automatically save to the `recordings/` folder:

```bash
python -m src.record_audio recordings/my_sample.wav --seconds 5 --sr 16000
python -m src.detect_emotion recordings/my_sample.wav
```

If you get device errors, check Windows privacy settings: Settings → Privacy & security → Microphone → Allow apps to access your microphone.

### 3) Streamlit app

```bash
streamlit run streamlit_app.py
```

Upload a short clip (3–10s). You'll see the top emotions and scores.

### Spotify previews in the web app

To enable automatic Spotify lookups and 30s previews inside the Streamlit app:

1. Create a Spotify developer application at https://developer.spotify.com/dashboard.
2. Copy the **Client ID** and **Client Secret**.
3. Set them, plus a redirect URI (default `http://localhost:8501`), as environment variables before launching Streamlit:

   ```powershell
   setx SPOTIFY_CLIENT_ID "your_client_id_here"
   setx SPOTIFY_CLIENT_SECRET "your_client_secret_here"
   setx SPOTIFY_REDIRECT_URI "http://localhost:8501"
   ```

4. Restart your terminal and re-run `streamlit run streamlit_app.py`.

The sidebar will confirm when Spotify credentials are detected, and matching tracks will appear with preview audio players.

### Full-song playback through Spotify Connect

Once previews are enabled, you can also control Spotify playback directly from the Streamlit page:

1. Make sure the environment variables above are set (including `SPOTIFY_REDIRECT_URI`).
2. Launch the Streamlit app and click **Connect to Spotify** in the sidebar. This opens the OAuth login—approve access.
3. After redirecting back to the app, pick a device from the **Playback device** dropdown (open the Spotify app on that device first).
4. Click any **Play on Spotify** button underneath a recommendation to start playback on the selected device.

Playback requires a Spotify Premium account because it uses the official Web API with `user-modify-playback-state` scope.

## Tips
- Best results with clear, single-speaker audio at 16 kHz mono.
- Keep clips short (5–15s) to reduce latency.
- Supported formats depend on your system ffmpeg setup; WAV is most reliable.

## Deployment

To deploy this app to a public URL (instead of localhost), see [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md).

**Quick deployment with Streamlit Cloud:**
1. Push your code to GitHub
2. Go to https://streamlit.io/cloud
3. Sign in with GitHub and deploy
4. Your app will be live at `https://your-app-name.streamlit.app`

See the deployment guide for detailed instructions and other hosting options.

## Model
Uses the HuggingFace model `superb/hubert-large-superb-er`, fine-tuned for speech emotion recognition.

## License
MIT


