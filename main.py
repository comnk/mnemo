import streamlit as st

from load_yt_video import load_youtube_video_transcript

st.title("Mnemo - Your Memory Companion")
st.write("Ever have trouble remembering what you learned from YouTube videos, articles, or podcasts? Mnemo is here to help you retain and recall information effortlessly.")

youtube_id = st.text_input("Enter YouTube Video ID:")

if st.button("Load Video"):
    transcript = load_youtube_video_transcript(youtube_id)
    st.write("Button clicked!")
    st.write(f"Transcript for video ID {youtube_id}:")
    st.write(transcript)