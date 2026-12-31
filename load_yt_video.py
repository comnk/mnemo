from youtube_transcript_api import YouTubeTranscriptApi

def load_youtube_video_transcript(video_link):
    video_id = video_link.split("v=")[1]
    ytt_api = YouTubeTranscriptApi()
    transcript = ytt_api.fetch(video_id)
    return transcript