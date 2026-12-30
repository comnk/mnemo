import streamlit as st

from youtube_transcript_api import YouTubeTranscriptApi

video_id = ""
ytt_api = YouTubeTranscriptApi()
ytt_api.fetch(video_id)