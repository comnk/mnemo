"""Pick out the parts of a video's transcript that a question is about."""

import re

SECONDS_BEFORE = 60
SECONDS_AFTER = 90
RANGE_PADDING = 30
MAX_RANGE_SECONDS = 10 * 60
MAX_EARLIER_SEGMENTS = 3

TIMESTAMP = re.compile(r"(?<![\d:])(?:(\d{1,2}):)?(\d{1,3}):([0-5]\d)(?![\d:])")

# What may sit between the two times of a range. "and" needs "between".
RANGE_JOINER = re.compile(r"\s*(?:to|until|till|through|thru|-|–|—)\s*", re.I)

# Words too common to say anything about a question's topic.
STOPWORDS = frozenset(
    "about again also and are because been but can could did does doing explain "
    "for from had has have how into its just like mean means more much not now "
    "one our over said say says she should some than that the their them then "
    "there these they thing this those through very video was way were what when "
    "where which who why will with would you your".split()
)


def parse_time_range(question: str) -> tuple[int, int] | None:
    """Return the (start, end) seconds the question is about.

    A single time gives the same start and end. Only the first time or range
    written in the question counts.
    """
    matches = list(TIMESTAMP.finditer(question))

    if not matches:
        return None

    start = end = _to_seconds(matches[0])

    if len(matches) > 1:
        joiner = question[matches[0].end() : matches[1].start()]
        lead = question[: matches[0].start()].lower().rstrip()
        is_between = lead.endswith("between") and joiner.strip().lower() == "and"

        if is_between or RANGE_JOINER.fullmatch(joiner):
            end = _to_seconds(matches[1])

    return min(start, end), max(start, end)


def _to_seconds(match: re.Match) -> int:
    hours, minutes, seconds = (int(part or 0) for part in match.groups())

    return hours * 3600 + minutes * 60 + seconds


def format_timestamp(seconds: float) -> str:
    minutes, seconds = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)

    if hours:
        return f"{hours}:{minutes:02}:{seconds:02}"

    return f"{minutes}:{seconds:02}"


def get_transcript_window(
    segments: list[dict], start: float, end: float
) -> list[dict]:
    """Return the segments that overlap the window around start to end."""
    if start == end:
        before, after = SECONDS_BEFORE, SECONDS_AFTER
    else:
        before = after = RANGE_PADDING

    window_start = max(0, start - before)
    window_end = end + after

    return [
        segment
        for segment in segments
        if segment["start"] <= window_end
        and segment["start"] + segment["duration"] >= window_start
    ]


def find_earlier_segments(
    segments: list[dict], question: str, before: float
) -> list[dict]:
    """Return a few segments before `before` that share words with the question."""
    keywords = _keywords(question)
    scored = [
        (len(keywords & _keywords(segment["text"])), segment)
        for segment in segments
        if segment["start"] < before
    ]
    matches = sorted(
        (item for item in scored if item[0]), key=lambda item: item[0], reverse=True
    )

    return sorted(
        (segment for _, segment in matches[:MAX_EARLIER_SEGMENTS]),
        key=lambda segment: segment["start"],
    )


def build_video_context(
    segments: list[dict],
    title: str,
    start: float,
    end: float,
    question: str,
    notes: str = "",
) -> dict:
    window = get_transcript_window(segments, start, end)
    earlier = (
        find_earlier_segments(segments, question, before=window[0]["start"])
        if window
        else []
    )

    return {
        "title": title,
        "start": start,
        "end": end,
        "transcript": window,
        "earlier_transcript": earlier,
        "notes": notes.strip(),
    }


def _keywords(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())

    return {word for word in words if len(word) > 2 and word not in STOPWORDS}
