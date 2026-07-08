"""pyannote.audioによる話者識別."""

from __future__ import annotations

import os
from pathlib import Path

from .models import SpeakerTurn

DEFAULT_PIPELINE = os.environ.get(
    "WHOSPOKE_PYANNOTE_PIPELINE", "pyannote/speaker-diarization-3.1"
)


class DiarizationError(RuntimeError):
    """話者識別が実行できない場合の例外."""


class Diarizer:
    """pyannote.audioパイプラインで話者人数推定と発言区間取得を行う."""

    def __init__(self, pipeline_name: str = DEFAULT_PIPELINE):
        self.pipeline_name = pipeline_name
        self._pipeline = None

    def _load(self):
        if self._pipeline is None:
            from pyannote.audio import Pipeline

            token = (
                os.environ.get("WHOSPOKE_HF_TOKEN")
                or os.environ.get("HF_TOKEN")
                or os.environ.get("HUGGINGFACE_TOKEN")
                or None
            )
            pipeline = Pipeline.from_pretrained(
                self.pipeline_name, use_auth_token=token
            )
            if pipeline is None:
                raise DiarizationError(
                    "pyannoteパイプラインをロードできませんでした。"
                    "Hugging Faceトークン（環境変数 HF_TOKEN）と"
                    "モデル利用規約への同意を確認してください。"
                )
            self._pipeline = pipeline
        return self._pipeline

    def diarize(self, wav_path: Path) -> list[SpeakerTurn]:
        """WAVを解析し、話者ラベル付きの発言区間を返す."""
        pipeline = self._load()
        diarization = pipeline(str(wav_path))
        turns = []
        for segment, _, speaker in diarization.itertracks(yield_label=True):
            turns.append(
                SpeakerTurn(
                    start=float(segment.start),
                    end=float(segment.end),
                    speaker=str(speaker),
                )
            )
        turns.sort(key=lambda t: t.start)
        return turns
