"""Whisperによる日本語文字起こし."""

from __future__ import annotations

import os
from pathlib import Path

from .models import TranscriptSegment

# 精度と速度のバランスから既定は small。環境変数で変更可能。
DEFAULT_MODEL = os.environ.get("WHOSPOKE_WHISPER_MODEL", "small")


class Transcriber:
    """WhisperモデルをロードしてWAVファイルを文字起こしする."""

    def __init__(self, model_name: str = DEFAULT_MODEL):
        self.model_name = model_name
        self._model = None

    def _load(self):
        if self._model is None:
            import whisper

            self._model = whisper.load_model(self.model_name)
        return self._model

    def transcribe(self, wav_path: Path) -> list[TranscriptSegment]:
        """WAVを日本語で文字起こしし、発言区間（開始・終了時刻付き）を返す."""
        model = self._load()
        result = model.transcribe(str(wav_path), language="ja", verbose=False)
        segments = []
        for seg in result.get("segments", []):
            text = seg["text"].strip()
            if not text:
                continue
            segments.append(
                TranscriptSegment(
                    start=float(seg["start"]),
                    end=float(seg["end"]),
                    text=text,
                )
            )
        return segments
