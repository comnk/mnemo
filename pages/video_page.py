import streamlit as st

from ai.gemini_client import GeminiClient
from ai.prompt import SYSTEM_PROMPT, build_prompt
from load_yt_video import load_youtube_video_transcript
from services.ai_context_service import (
    MAX_RANGE_SECONDS,
    build_video_context,
    parse_time_range,
)

st.set_page_config(layout="wide")

video = st.session_state.get("video")

if not video or video.status != "confirmed":
    st.switch_page("main.py")

# One conversation per video.
chat = st.session_state.get("chat")

if not chat or chat["video_id"] != video.video_id:
    chat = st.session_state.chat = {
        "video_id": video.video_id,
        "client": None,
        "messages": [],
        "last_range": None,
        "pending": None,  # the question being answered
    }

# Anything that reruns the page would cut off a reply, so lock it meanwhile.
busy = chat["pending"] is not None


def submit_question():
    chat["pending"] = st.session_state.question_input


def answer(question):
    """Yield the reply to a question, piece by piece."""
    if transcript is None:
        yield "I can't answer without the transcript, which failed to load."
        return

    time_range = parse_time_range(question) or chat["last_range"]

    if time_range is None:
        yield "Which part of the video is this about? Include a time, such as 12:34."
        return

    start, end = time_range

    if end - start > MAX_RANGE_SECONDS:
        minutes = MAX_RANGE_SECONDS // 60
        yield f"That section is too long. Ask about {minutes} minutes or less."
        return

    context = build_video_context(
        transcript,
        title=video.title,
        start=start,
        end=end,
        question=question,
        notes=st.session_state.get("video_notes_input", ""),
    )

    if not context["transcript"]:
        yield "There is no transcript near that time. Check the time and try again."
        return

    chat["last_range"] = time_range

    if chat["client"] is None:
        chat["client"] = GeminiClient(system_instruction=SYSTEM_PROMPT)

    yield from chat["client"].stream(build_prompt(context, question))


if st.button("Back to Home", disabled=busy):
    del st.session_state.video
    del st.session_state.chat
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
            disabled=busy,
        )

    with transcript_tab:
        transcript = None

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

conversation = st.container()

with conversation:
    for message in chat["messages"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

with st.container():
    st.chat_input(
        "Ask about a moment, e.g. At 2:10, why...?",
        key="question_input",
        on_submit=submit_question,
        disabled=busy,
    )

if busy:
    question = chat["pending"]
    chat["messages"].append({"role": "user", "content": question})
    reply = []

    def collect():
        for chunk in answer(question):
            reply.append(chunk)
            yield chunk

    try:
        with conversation:
            with st.chat_message("user"):
                st.markdown(question)
            with st.chat_message("assistant"):
                st.write_stream(collect())

    except Exception as e:
        reply.append(f"\n\nSomething went wrong: {e}")

    finally:
        # Runs even if the reply is interrupted: keep what arrived and unlock.
        chat["messages"].append({"role": "assistant", "content": "".join(reply)})
        chat["pending"] = None

    st.rerun()
