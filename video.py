from dataclasses import dataclass

@dataclass
class Video:
    title: str
    video_id: str
    thumbnail_url: str
    author_name: str
    status: str