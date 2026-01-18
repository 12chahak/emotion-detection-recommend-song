import tempfile
import time
from pathlib import Path

import pandas as pd
import streamlit as st

from src.detect_emotion import (
    SONG_REGIONS,
    classify_emotions,
    _songs_for_emotion,
    normalize_emotion_label,
)
from src.spotify_helper import (
    exchange_code_for_token,
    fetch_spotify_tracks,
    list_devices,
    refresh_token,
    spotify_authorize_url,
    spotify_enabled,
    start_playback,
)


st.set_page_config(page_title="AI Voice Emotion Detector", page_icon="🎙️", layout="centered")
st.title("🎙️ AI Voice Emotion Detector")
st.write("Upload a short audio clip (3–10s) to detect emotions.")


if "spotify_auth" not in st.session_state:
    st.session_state.spotify_auth = {
        "token_info": None,
        "device_id": "",
        "devices": [],
    }


def _ensure_spotify_token():
    token_info = st.session_state.spotify_auth.get("token_info")
    if token_info and token_info.get("expires_at") and token_info["expires_at"] - time.time() < 60:
        refreshed = refresh_token(token_info)
        if refreshed:
            st.session_state.spotify_auth["token_info"] = refreshed
            return refreshed
        st.session_state.spotify_auth["token_info"] = None
        return None
    return token_info


# Handle Spotify OAuth redirect code
query_params = st.experimental_get_query_params()
auth_code = query_params.get("code", [None])[0]
if auth_code and st.session_state.spotify_auth.get("token_info") is None:
    token_info = exchange_code_for_token(auth_code)
    if token_info:
        st.session_state.spotify_auth["token_info"] = token_info
        st.success("Spotify account connected! Select a device in the sidebar.")
    # Clear query params to avoid re-processing the code
    query_params.pop("code", None)
    st.experimental_set_query_params(**query_params)

with st.sidebar:
    model_name = st.text_input("Model", value="superb/hubert-large-superb-er", help="HuggingFace model id")
    top_k = st.slider("Top-K emotions", min_value=1, max_value=10, value=5)
    song_count = st.slider("Songs to recommend", min_value=1, max_value=5, value=3)
    song_region = st.radio(
        "Song catalog",
        options=["Both", "Hollywood", "Bollywood"],
        index=0,
    )
    st.caption("Configure Spotify credentials for previews and playback.")

    st.markdown("---")
    st.subheader("Spotify Playback")
    if not spotify_enabled():
        st.info("Set SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, and SPOTIFY_REDIRECT_URI to enable login.")
    else:
        token_info = _ensure_spotify_token()
        if token_info:
            st.success("Spotify connected")
            if not st.session_state.spotify_auth["devices"]:
                st.session_state.spotify_auth["devices"] = list_devices(token_info)
            if st.button("Refresh devices"):
                st.session_state.spotify_auth["devices"] = list_devices(token_info)

            devices = st.session_state.spotify_auth["devices"]
            if devices:
                device_options = {
                    f"{d['name']} ({d['type']}){' • active' if d['is_active'] else ''}": d["id"] for d in devices
                }
                selected_label = st.selectbox("Playback device", list(device_options.keys()))
                st.session_state.spotify_auth["device_id"] = device_options.get(selected_label, "")
            else:
                st.warning("Open Spotify on a device (phone / desktop) and press refresh.")
        else:
            auth_url = spotify_authorize_url(state="streamlit")
            if auth_url:
                st.markdown(f"[Connect to Spotify]({auth_url})")
            else:
                st.error("Spotify OAuth could not be initialized. Check environment variables.")

uploaded = st.file_uploader("Upload audio (wav/mp3/flac)", type=["wav", "mp3", "flac", "ogg", "m4a"])

if uploaded is not None:
    # Save to a temp file so transformers can read it
    suffix = Path(uploaded.name).suffix or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded.read())
        tmp_path = tmp.name

    st.audio(tmp_path)

    with st.spinner("Analyzing emotions..."):
        results = classify_emotions(tmp_path, model_name=model_name)

    if not results:
        st.error("No results returned. Try another clip.")
    else:
        sorted_results = sorted(results, key=lambda r: r.get("score", 0.0), reverse=True)[:top_k]
        st.subheader("Predicted Emotions")
        for r in sorted_results:
            st.write(f"{r['label']} — {r['score']:.3f}")

        chart_data = pd.DataFrame(
            {
                "emotion": [r["label"] for r in sorted_results],
                "score": [r["score"] for r in sorted_results],
            }
        ).set_index("emotion")
        st.bar_chart(chart_data)

        raw_label = sorted_results[0]["label"]
        top_label = normalize_emotion_label(raw_label)  # Normalize: "hap" -> "happy", "neu" -> "neutral", etc.
        st.success(f"Dominant emotion: {top_label} (detected as: {raw_label})")

        # Song recommendations section
        st.subheader("Song Recommendations")
        chosen_regions = SONG_REGIONS if song_region.lower() == "both" else (song_region.lower(),)

        for region in chosen_regions:
            st.write(f"**{region.capitalize()} picks for a {top_label} mood**")
            songs = _songs_for_emotion(top_label, region)
            for song in songs[:song_count]:
                st.write(f"- {song}")

            spotify_tracks = fetch_spotify_tracks(top_label, limit=song_count, region=region)
            token_info = _ensure_spotify_token()
            device_id = st.session_state.spotify_auth.get("device_id")

            if spotify_tracks:
                with st.expander(f"Spotify previews ({region.capitalize()})", expanded=True):
                    for idx, track in enumerate(spotify_tracks):
                        st.markdown(f"[{track['title']} — {track['artists']}]({track['url']})")
                        if track["preview_url"]:
                            st.audio(track["preview_url"])
                        if token_info and device_id and track["uri"]:
                            if st.button(
                                f"Play on Spotify ({region.capitalize()}) #{idx+1}",
                                key=f"play_{region}_{idx}",
                            ):
                                success = start_playback(token_info, device_id, track["uri"])
                                if success:
                                    st.success("Playing on your Spotify device!")
                                else:
                                    st.error("Unable to start playback. Make sure the device is active.")
            else:
                if spotify_enabled():
                    st.info(f"No Spotify previews available for {region} catalog.")
                else:
                    st.info("Set Spotify credentials to enable automatic previews.")

st.caption("Model: superb/hubert-large-superb-er (HuggingFace)")




