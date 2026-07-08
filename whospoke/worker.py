"""録音停止後のAI処理（Whisper → pyannote → 統合）をバックグラウンド実行する."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QThread, Signal

from .models import Utterance


class AnalysisWorker(QThread):
    """WAVファイルを解析するワーカースレッド.

    GUIをブロックしないよう、Whisper・pyannoteの重い処理を別スレッドで行う。
    """

    progress = Signal(str)
    finished_ok = Signal(list)  # list[Utterance]
    failed = Signal(str)

    def __init__(self, wav_path: Path, parent=None):
        super().__init__(parent)
        self.wav_path = Path(wav_path)

    def run(self) -> None:
        try:
            utterances = self._analyze()
        except Exception as exc:  # GUIへ通知するため広く捕捉する
            self.failed.emit(str(exc))
            return
        self.finished_ok.emit(utterances)

    def _analyze(self) -> list[Utterance]:
        from .merger import merge
        from .transcriber import Transcriber

        self.progress.emit("Whisperで文字起こし中...")
        segments = Transcriber().transcribe(self.wav_path)

        self.progress.emit("pyannote.audioで話者識別中...")
        turns = []
        try:
            from .diarizer import Diarizer

            turns = Diarizer().diarize(self.wav_path)
        except Exception as exc:
            # 話者識別が使えなくても文字起こし結果は表示する
            self.progress.emit(f"話者識別をスキップしました: {exc}")

        self.progress.emit("結果を統合中...")
        return merge(segments, turns)
