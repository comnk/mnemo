import streamlit as st

from load_yt_video import (
    load_youtube_video_transcript,
    extract_video_id
)

st.title("Mnemo - Your Memory Companion")

st.write(
    "Ever have trouble remembering what you learned from "
    "YouTube videos, articles, or podcasts? "
    "Mnemo is here to help you retain and recall information effortlessly."
)

youtube_url = st.text_input("Enter YouTube Video Link:")

if st.button("Load Video"):

    if not youtube_url:
        st.warning("Please enter a YouTube URL.")

    else:
        try:
            video_id = extract_video_id(youtube_url)

            st.subheader("Your Video")

            st.video(f"https://www.youtube.com/watch?v={video_id}")

            with st.spinner("Loading transcript..."):
                transcript = load_youtube_video_transcript(youtube_url)

            st.success("Video and transcript loaded!")

            st.subheader("Transcript")

            for segment in transcript:
                timestamp = segment["start"]
                text = segment["text"]

                st.write(f"**{timestamp:.1f}s:** {text}")

        except Exception as e:
            st.error(f"Something went wrong: {e}")