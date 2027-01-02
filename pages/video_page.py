import streamlit as st

from load_yt_video import load_youtube_video_transcript

st.set_page_config(layout="wide")

video = st.session_state.get("video")

if not video or video.status != "confirmed":
    st.switch_page("main.py")

if st.button("Back to Home"):
    del st.session_state.video
    st.switch_page("main.py")

video_url = f"https://www.youtube.com/watch?v={video.video_id}"

video_column, tabs_column = st.columns([3, 2], gap="large")

with video_column:
    st.video(video_url)

with tabs_column:
    video_notes_tab, transcript_tab = st.tabs(["Video Notes", "Transcript"])

    with video_notes_tab:
        st.text_area(
            "Take notes while watching the video",
            height=320,
            key="video_notes_input",
        )

    with transcript_tab:
        try:
            with st.spinner("Loading transcript..."):
                transcript = load_youtube_video_transcript(video_url)

            # Fixed height so a long transcript scrolls beside the video.
            with st.container(height=360):
                for segment in transcript:
                    timestamp = segment["start"]
                    text = segment["text"]

                    st.write(f"**{timestamp:.1f}s:** {text}")

        except Exception as e:
            st.error(f"Could not load the transcript: {e}")

st.divider()
st.subheader("AI Learning Assistant", anchor=False)

with st.container():
    st.chat_input("Ask a question about this video", key="question_input")
