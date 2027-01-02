import streamlit as st

from load_yt_video import (
    extract_video_id,
    get_video_details,
    video_dialog
)
from video import Video

st.title("Mnemo - Your Memory Companion", anchor=False)

st.write(
    "Ever have trouble remembering what you learned from "
    "YouTube videos, articles, or podcasts? "
    "Mnemo is here to help you retain and recall information effortlessly."
)

video_page = st.Page("pages/video_page.py")

youtube_url = st.text_input("Enter YouTube Video Link:", key="youtube_url")

if st.button("Load Video"):
    st.session_state.pop("video", None)

    if not youtube_url:
        st.warning("Please enter a YouTube URL.")

    else:
        try:
            video_id = extract_video_id(youtube_url)

            title, thumbnail_url, author_name = get_video_details(video_id)

            st.session_state.video = Video(
                title=title,
                thumbnail_url=thumbnail_url,
                video_id=video_id,
                author_name=author_name,
                status="pending",
            )

        except Exception as e:
            st.error(f"Something went wrong: {e}")

video = st.session_state.get("video")

if video and video.status == "pending":
    video_dialog(video.title, video.thumbnail_url, video.author_name)
