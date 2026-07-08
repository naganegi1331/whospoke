"""解析結果のTXT / CSV保存."""

from __future__ import annotations

import csv
from pathlib import Path

from .models import Utterance, format_timestamp

CSV_HEADER = ["開始", "終了", "話者", "発言"]


def to_display_text(utterances: list[Utterance]) -> str:
    """画面表示用テキスト（話者名の下に発言）を生成する."""
    blocks = []
    for u in utterances:
        blocks.append(f"{u.speaker}\n{u.text}")
    return "\n\n".join(blocks)


def save_txt(utterances: list[Utterance], path: Path) -> None:
    """TXT形式で保存する（時刻・話者・発言）."""
    lines = []
    for u in utterances:
        lines.append(
            f"[{format_timestamp(u.start)} - {format_timestamp(u.end)}] {u.speaker}"
        )
        lines.append(u.text)
        lines.append("")
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def save_csv(utterances: list[Utterance], path: Path) -> None:
    """CSV形式（開始, 終了, 話者, 発言）で保存する.

    ExcelでUTF-8を正しく開けるようBOM付きで保存する。
    """
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(CSV_HEADER)
        for u in utterances:
            writer.writerow(
                [
                    format_timestamp(u.start),
                    format_timestamp(u.end),
                    u.speaker,
                    u.text,
                ]
            )
