"""WhoSpoke メインウィンドウ（PySide6）."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from .exporter import save_csv, save_txt, to_display_text
from .models import Utterance, format_clock
from .recorder import AudioRecorder
from .worker import AnalysisWorker


def _hline() -> QFrame:
    line = QFrame()
    line.setFrameShape(QFrame.Shape.HLine)
    line.setFrameShadow(QFrame.Shadow.Sunken)
    return line


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("WhoSpoke - 話者識別 文字起こし")
        self.resize(560, 720)

        self.recorder = AudioRecorder()
        self.worker: AnalysisWorker | None = None
        self.utterances: list[Utterance] = []
        self._elapsed_seconds = 0

        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._tick)

        self._build_ui()

    # ---------------------------------------------------------------- UI構築
    def _build_ui(self) -> None:
        central = QWidget()
        layout = QVBoxLayout(central)

        # 保存フォルダ
        layout.addWidget(QLabel("保存フォルダ"))
        folder_row = QHBoxLayout()
        self.folder_edit = QLineEdit(str(Path.home() / "WhoSpoke"))
        browse_btn = QPushButton("参照")
        browse_btn.clicked.connect(self._browse_folder)
        folder_row.addWidget(self.folder_edit)
        folder_row.addWidget(browse_btn)
        layout.addLayout(folder_row)
        layout.addWidget(_hline())

        # 録音状態
        layout.addWidget(QLabel("録音状態"))
        self.rec_label = QLabel("停止中")
        self.rec_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(self.rec_label)
        layout.addWidget(QLabel("録音時間"))
        self.time_label = QLabel("00:00:00")
        self.time_label.setStyleSheet("font-size: 20px; font-family: monospace;")
        layout.addWidget(self.time_label)
        layout.addWidget(_hline())

        # 録音開始 / 録音停止
        self.start_btn = QPushButton("録音開始")
        self.start_btn.clicked.connect(self._start_recording)
        self.stop_btn = QPushButton("録音停止")
        self.stop_btn.clicked.connect(self._stop_recording)
        self.stop_btn.setEnabled(False)
        layout.addWidget(self.start_btn)
        layout.addWidget(self.stop_btn)
        layout.addWidget(_hline())

        # 文字起こし結果
        layout.addWidget(QLabel("文字起こし結果"))
        self.result_view = QTextEdit()
        self.result_view.setReadOnly(True)
        layout.addWidget(self.result_view, stretch=1)

        # ステータス
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(self.status_label)
        layout.addWidget(_hline())

        # TXT保存 / CSV保存
        self.txt_btn = QPushButton("TXT保存")
        self.txt_btn.clicked.connect(self._save_txt)
        self.csv_btn = QPushButton("CSV保存")
        self.csv_btn.clicked.connect(self._save_csv)
        self.txt_btn.setEnabled(False)
        self.csv_btn.setEnabled(False)
        layout.addWidget(self.txt_btn)
        layout.addWidget(self.csv_btn)

        self.setCentralWidget(central)

    # ------------------------------------------------------------------ 録音
    def _browse_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(
            self, "保存フォルダを選択", self.folder_edit.text()
        )
        if folder:
            self.folder_edit.setText(folder)

    def _start_recording(self) -> None:
        try:
            self.recorder.start()
        except Exception as exc:
            QMessageBox.critical(self, "録音エラー", f"録音を開始できません:\n{exc}")
            return
        self._elapsed_seconds = 0
        self.time_label.setText("00:00:00")
        self.rec_label.setText("● REC")
        self.rec_label.setStyleSheet(
            "font-size: 20px; font-weight: bold; color: red;"
        )
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.status_label.setText("録音中...")
        self._timer.start()

    def _stop_recording(self) -> None:
        self._timer.stop()
        audio = self.recorder.stop()
        self.rec_label.setText("停止中")
        self.rec_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)

        if len(audio) == 0:
            self.status_label.setText("録音データがありません。")
            return

        try:
            wav_path = self.recorder.save_wav(audio, Path(self.folder_edit.text()))
        except Exception as exc:
            QMessageBox.critical(self, "保存エラー", f"WAVを保存できません:\n{exc}")
            return
        self.status_label.setText(f"保存しました: {wav_path}")
        self._start_analysis(wav_path)

    def _tick(self) -> None:
        self._elapsed_seconds += 1
        self.time_label.setText(format_clock(self._elapsed_seconds))

    # -------------------------------------------------------------- AI処理
    def _start_analysis(self, wav_path: Path) -> None:
        self.start_btn.setEnabled(False)
        self.result_view.setPlainText("解析中です。しばらくお待ちください...")
        self.worker = AnalysisWorker(wav_path)
        self.worker.progress.connect(self.status_label.setText)
        self.worker.finished_ok.connect(self._on_analysis_done)
        self.worker.failed.connect(self._on_analysis_failed)
        self.worker.start()

    def _on_analysis_done(self, utterances: list) -> None:
        self.utterances = utterances
        self.result_view.setPlainText(to_display_text(utterances))
        has_result = bool(utterances)
        self.txt_btn.setEnabled(has_result)
        self.csv_btn.setEnabled(has_result)
        self.start_btn.setEnabled(True)
        self.status_label.setText(
            "解析が完了しました。" if has_result else "音声を検出できませんでした。"
        )

    def _on_analysis_failed(self, message: str) -> None:
        self.start_btn.setEnabled(True)
        self.status_label.setText("解析に失敗しました。")
        QMessageBox.critical(self, "解析エラー", message)

    # -------------------------------------------------------------- 結果保存
    def _default_save_path(self, suffix: str) -> str:
        return str(Path(self.folder_edit.text()) / f"transcript{suffix}")

    def _save_txt(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, "TXT保存", self._default_save_path(".txt"), "テキスト (*.txt)"
        )
        if not path:
            return
        save_txt(self.utterances, Path(path))
        self.status_label.setText(f"TXTを保存しました: {path}")

    def _save_csv(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, "CSV保存", self._default_save_path(".csv"), "CSV (*.csv)"
        )
        if not path:
            return
        save_csv(self.utterances, Path(path))
        self.status_label.setText(f"CSVを保存しました: {path}")

    # ------------------------------------------------------------------ 終了
    def closeEvent(self, event) -> None:
        if self.recorder.is_recording:
            self.recorder.stop()
        if self.worker is not None and self.worker.isRunning():
            self.worker.wait(2000)
        super().closeEvent(event)
