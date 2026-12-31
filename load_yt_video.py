from urllib.parse import urlparse, parse_qs
from youtube_transcript_api import YouTubeTranscriptApi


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


def load_youtube_video_transcript(video_url: str):
    video_id = extract_video_id(video_url)

    ytt_api = YouTubeTranscriptApi()
    transcript = ytt_api.fetch(video_id)

    return transcript.to_raw_data()