"""マイク録音（sounddevice）とWAV保存（soundfile）."""

from __future__ import annotations

import threading
from datetime import datetime
from pathlib import Path

import numpy as np

SAMPLE_RATE = 16_000  # Whisper / pyannote が16kHzを想定
CHANNELS = 1


class AudioRecorder:
    """マイクからの録音を開始・停止し、WAVファイルへ保存する."""

    def __init__(self, samplerate: int = SAMPLE_RATE, channels: int = CHANNELS):
        self.samplerate = samplerate
        self.channels = channels
        self._stream = None
        self._chunks: list[np.ndarray] = []
        self._lock = threading.Lock()
        self._recording = False

    @property
    def is_recording(self) -> bool:
        return self._recording

    def start(self) -> None:
        """録音を開始する."""
        if self._recording:
            return
        import sounddevice as sd

        self._chunks = []

        def callback(indata, frames, time_info, status):
            with self._lock:
                self._chunks.append(indata.copy())

        self._stream = sd.InputStream(
            samplerate=self.samplerate,
            channels=self.channels,
            dtype="float32",
            callback=callback,
        )
        self._stream.start()
        self._recording = True

    def stop(self) -> np.ndarray:
        """録音を停止し、録音データ（float32）を返す."""
        if not self._recording:
            return np.zeros((0, self.channels), dtype=np.float32)
        self._stream.stop()
        self._stream.close()
        self._stream = None
        self._recording = False
        with self._lock:
            if self._chunks:
                audio = np.concatenate(self._chunks, axis=0)
            else:
                audio = np.zeros((0, self.channels), dtype=np.float32)
            self._chunks = []
        return audio

    def save_wav(self, audio: np.ndarray, folder: Path) -> Path:
        """録音データを yyyy-MM-dd_HHmmss.wav として保存する."""
        import soundfile as sf

        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        filename = datetime.now().strftime("%Y-%m-%d_%H%M%S") + ".wav"
        path = folder / filename
        sf.write(path, audio, self.samplerate, subtype="PCM_16")
        return path
