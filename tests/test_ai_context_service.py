import pytest

from services.ai_context_service import (
    build_video_context,
    format_timestamp,
    get_transcript_window,
    parse_time_range,
)


def segment(start, text="filler", duration=10):
    return {"start": start, "duration": duration, "text": text}


@pytest.mark.parametrize(
    "question, expected",
    [
        ("At 12:34, why?", (754, 754)),
        ("What happens at 1:02:03?", (3723, 3723)),
        ("What about 0:05", (5, 5)),
        ("Explain from 0:48 to 1:07", (48, 67)),
        ("What is said 0:48-1:07?", (48, 67)),
        ("Between 0:48 and 1:07, why?", (48, 67)),
        ("From 1:07 to 0:48", (48, 67)),
        ("Compare 0:48 and 5:00", (48, 48)),
        ("Why are partitions split?", None),
        ("Is the ratio 3:1?", None),
    ],
)
def test_parse_time_range(question, expected):
    assert parse_time_range(question) == expected


def test_format_timestamp():
    assert format_timestamp(754.8) == "12:34"
    assert format_timestamp(3723) == "1:02:03"


def test_window_keeps_only_overlapping_segments():
    # The window around 754 runs from 694 to 844.
    segments = [segment(start) for start in (683, 684, 754, 844, 845)]

    window = get_transcript_window(segments, 754, 754)

    assert [s["start"] for s in window] == [684, 754, 844]


def test_window_near_the_start_of_a_video():
    segments = [segment(0), segment(90), segment(130)]

    assert get_transcript_window(segments, 5, 5) == segments[:2]


def test_window_covers_a_whole_range():
    # 120 to 480, plus 30 seconds each side, is 90 to 510.
    segments = [segment(start) for start in (79, 80, 300, 510, 511)]

    window = get_transcript_window(segments, 120, 480)

    assert [s["start"] for s in window] == [80, 300, 510]


def test_context_adds_earlier_segments_about_the_question():
    segments = [
        segment(10, "A topic has partitions"),
        segment(20, "Welcome to the channel"),
        segment(754, "Consumers form groups"),
    ]

    context = build_video_context(
        segments, "Kafka", 754, 754, "Why are there partitions?", notes="  mine  "
    )

    assert context["earlier_transcript"] == [segments[0]]
    assert context["transcript"] == [segments[2]]
    assert context["notes"] == "mine"
