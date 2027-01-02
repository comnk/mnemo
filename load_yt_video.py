import requests
import streamlit as st

from urllib.parse import urlparse, parse_qs
from youtube_transcript_api import YouTubeTranscriptApi

video_page = st.Page("pages/video_page.py")

def extract_video_id(video_url: str) -> str:
    parsed_url = urlparse(video_url)

    if parsed_url.hostname in ("www.youtube.com", "youtube.com", "m.youtube.com"):
        if parsed_url.path == "/watch":
            video_id = parse_qs(parsed_url.query).get("v", [None])[0]

        elif parsed_url.path.startswith(("/shorts/", "/embed/", "/live/")):
            video_id = parsed_url.path.split("/")[2]

        else:
            video_id = None

    elif parsed_url.hostname in ("youtu.be", "www.youtu.be"):
        video_id = parsed_url.path.lstrip("/").split("/")[0]

    else:
        video_id = None

    if not video_id:
        raise ValueError("Invalid YouTube URL.")

    return video_id


def get_video_details(video_id: str) -> tuple[str, str, str]:
    response = requests.get(
        "https://www.youtube.com/oembed",
        params={"url": f"https://www.youtube.com/watch?v={video_id}", "format": "json"},
        timeout=10,
    )

    if not response.ok:
        raise ValueError("Video not found or unavailable.")

    data = response.json()
    return data["title"], data["thumbnail_url"], data["author_name"]


@st.cache_data(show_spinner=False)
def load_youtube_video_transcript(video_url: str):
    video_id = extract_video_id(video_url)

    ytt_api = YouTubeTranscriptApi()
    transcript = ytt_api.fetch(video_id)

    return transcript.to_raw_data()

def confirm_video():
    st.session_state.video.status = "confirmed"


def cancel_video():
    del st.session_state.video
    st.session_state.youtube_url = ""


@st.dialog("Confirm video to watch", dismissible=False)
def video_dialog(video_title: str, thumbnail_url: str, author_name: str):
    st.image(thumbnail_url, width="stretch")
    st.subheader(video_title, anchor=False)
    st.subheader(author_name, anchor=False)
    st.write("Are you sure you want to watch this video?")
    yes_column, no_column = st.columns(2)

    if yes_column.button("Yes", on_click=confirm_video, use_container_width=True):
        st.switch_page(video_page)
    if no_column.button("No", on_click=cancel_video, use_container_width=True):
        st.rerun()
