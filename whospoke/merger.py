"""Whisperとpyannote.audioの結果を時刻情報で照合して統合する."""

from __future__ import annotations

import string

from .models import SpeakerTurn, TranscriptSegment, Utterance

UNKNOWN_SPEAKER = "Speaker ?"


def _overlap(a_start: float, a_end: float, b_start: float, b_end: float) -> float:
    """2区間の重なり秒数."""
    return max(0.0, min(a_end, b_end) - max(a_start, b_start))


def _speaker_for_segment(
    segment: TranscriptSegment, turns: list[SpeakerTurn]
) -> str | None:
    """文字起こし区間に最も重なる話者を返す。重なりがなければ最も近い話者."""
    if not turns:
        return None
    best_speaker = None
    best_overlap = 0.0
    for turn in turns:
        ov = _overlap(segment.start, segment.end, turn.start, turn.end)
        if ov > best_overlap:
            best_overlap = ov
            best_speaker = turn.speaker
    if best_speaker is not None:
        return best_speaker
    # 重なりがない場合は区間中心に最も近い発言区間の話者を採用する
    center = (segment.start + segment.end) / 2
    nearest = min(
        turns,
        key=lambda t: min(abs(t.start - center), abs(t.end - center)),
    )
    return nearest.speaker


def _speaker_label(index: int) -> str:
    """0 -> Speaker A, 1 -> Speaker B, ... 26 -> Speaker AA."""
    letters = string.ascii_uppercase
    name = ""
    index += 1
    while index > 0:
        index, rem = divmod(index - 1, 26)
        name = letters[rem] + name
    return f"Speaker {name}"


def merge(
    segments: list[TranscriptSegment], turns: list[SpeakerTurn]
) -> list[Utterance]:
    """文字起こし区間へ話者を割り当て、Speaker A/B/C...へ改名して返す.

    話者名は登場順にA, B, C...を割り当てる。
    話者識別結果が空の場合は全区間を Speaker A とする。
    """
    label_map: dict[str, str] = {}
    utterances: list[Utterance] = []
    for seg in sorted(segments, key=lambda s: s.start):
        raw = _speaker_for_segment(seg, turns)
        if raw is None:
            speaker = _speaker_label(0) if not turns else UNKNOWN_SPEAKER
        else:
            if raw not in label_map:
                label_map[raw] = _speaker_label(len(label_map))
            speaker = label_map[raw]
        utterances.append(
            Utterance(start=seg.start, end=seg.end, speaker=speaker, text=seg.text)
        )
    return utterances
