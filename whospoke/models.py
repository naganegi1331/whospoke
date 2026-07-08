"""共通データモデルと時刻フォーマット."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Utterance:
    """話者付き発言区間（結果統合後の1行）."""

    start: float  # 秒
    end: float  # 秒
    speaker: str  # "Speaker A" など
    text: str


@dataclass
class TranscriptSegment:
    """Whisperの文字起こし区間."""

    start: float
    end: float
    text: str


@dataclass
class SpeakerTurn:
    """pyannote.audioの話者発言区間."""

    start: float
    end: float
    speaker: str  # pyannoteの生ラベル（SPEAKER_00 など）


def format_timestamp(seconds: float) -> str:
    """秒を mm:ss.cc 形式（例 00:04.21）に変換する.

    CSV仕様の「00:00.00」フォーマットに対応する。
    60分を超える場合は分の桁が増える（例 75:01.50）。
    """
    if seconds < 0:
        seconds = 0.0
    total_centis = round(seconds * 100)
    centis = total_centis % 100
    total_secs = total_centis // 100
    secs = total_secs % 60
    minutes = total_secs // 60
    return f"{minutes:02d}:{secs:02d}.{centis:02d}"


def format_clock(seconds: float) -> str:
    """秒を hh:mm:ss 形式（録音時間表示用）に変換する."""
    if seconds < 0:
        seconds = 0.0
    total = int(seconds)
    return f"{total // 3600:02d}:{(total % 3600) // 60:02d}:{total % 60:02d}"
