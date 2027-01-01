import streamlit as st

from load_yt_video import (
    load_youtube_video_transcript,
    extract_video_id,
    get_video_details,
    video_dialog
)
from video import Video

st.title("Mnemo - Your Memory Companion")

st.write(
    "Ever have trouble remembering what you learned from "
    "YouTube videos, articles, or podcasts? "
    "Mnemo is here to help you retain and recall information effortlessly."
)

youtube_url = st.text_input("Enter YouTube Video Link:", key="youtube_url")

if st.button("Load Video"):
    st.session_state.pop("video", None)

    if not youtube_url:
        st.warning("Please enter a YouTube URL.")

    else:
        try:
            video_id = extract_video_id(youtube_url)

            title, thumbnail_url = get_video_details(video_id)

            st.session_state.video = Video(
                title=title,
                thumbnail_url=thumbnail_url,
                video_id=video_id,
                status="pending",
            )

        except Exception as e:
            st.error(f"Something went wrong: {e}")

video = st.session_state.get("video")

if video and video.status == "pending":
    video_dialog(video.title, video.thumbnail_url)

elif video and video.status == "confirmed":
    video_url = f"https://www.youtube.com/watch?v={video.video_id}"

    try:
        st.subheader("Your Video")

        st.video(video_url)

        with st.spinner("Loading transcript..."):
            transcript = load_youtube_video_transcript(video_url)

        st.success("Video and transcript loaded!")

        st.subheader("Transcript")

        for segment in transcript:
            timestamp = segment["start"]
            text = segment["text"]

            st.write(f"**{timestamp:.1f}s:** {text}")

    except Exception as e:
        st.error(f"Something went wrong: {e}")
