# WhoSpoke

話者識別対応 音声録音・文字起こしデスクトップアプリ（Windows / Python）

マイクから録音した音声をWAVで保存し、**Whisper**による日本語文字起こしと
**pyannote.audio**による話者識別を組み合わせて、会話内容を話者ごとに
表示・保存します。すべての処理はローカルPC上で実行され、音声データを
外部へ送信しません。

## 主な機能

- マイク録音（録音開始 / 録音停止、REC表示、録音時間表示）
- 録音停止時にWAVを自動保存（`yyyy-MM-dd_HHmmss.wav`）
- Whisperによる日本語文字起こし（発言の開始・終了時刻付き）
- pyannote.audioによる話者識別（Speaker A / B / C...）
- 両者の結果を時刻情報で照合し、話者付き文字起こしを画面表示
- TXT / CSV形式での保存

## 動作環境

- Windows 11（Linux / macOSでも動作します）
- Python 3.10以上

## セットアップ

```bash
python -m venv .venv
.venv\Scripts\activate      # Windows
pip install -r requirements.txt
```

### pyannote.audioのモデル準備

話者識別には Hugging Face のモデル
[`pyannote/speaker-diarization-3.1`](https://huggingface.co/pyannote/speaker-diarization-3.1)
を使用します。初回のみ以下が必要です。

1. Hugging Faceアカウントで上記モデル（および `pyannote/segmentation-3.0`）の利用規約に同意する
2. アクセストークンを環境変数に設定する

```bash
set HF_TOKEN=hf_xxxxxxxxxxxxxxxx    # Windows (cmd)
```

一度モデルがダウンロードされると、以降はインターネット接続なしで
利用できます。トークン未設定などで話者識別が実行できない場合は、
文字起こし結果のみ（全発言 Speaker A）が表示されます。

## 起動

```bash
python main.py
```

## 使い方

1. 「保存フォルダ」でWAV・結果の保存先を指定する（既定: `~/WhoSpoke`）
2. 「録音開始」で録音を開始する（`● REC` と録音時間が表示される）
3. 「録音停止」で録音を終了する — WAVが自動保存され、解析が自動実行される
4. 解析完了後、話者ごとの文字起こし結果が画面に表示される
5. 「TXT保存」「CSV保存」で結果をファイルに保存する

### CSVフォーマット

| 開始 | 終了 | 話者 | 発言 |
| --- | --- | --- | --- |
| 00:00.00 | 00:04.21 | Speaker A | こんにちは |
| 00:04.22 | 00:06.55 | Speaker B | こんにちは |

## 設定（環境変数）

| 環境変数 | 既定値 | 説明 |
| --- | --- | --- |
| `WHOSPOKE_WHISPER_MODEL` | `small` | Whisperモデルサイズ（`tiny`/`base`/`small`/`medium`/`large`） |
| `WHOSPOKE_PYANNOTE_PIPELINE` | `pyannote/speaker-diarization-3.1` | 話者識別パイプライン |
| `HF_TOKEN` | - | Hugging Faceアクセストークン |

## テスト

```bash
pip install pytest
pytest
```

## プロジェクト構成

```
main.py                 エントリポイント
whospoke/
  models.py             データモデル・時刻フォーマット
  recorder.py           マイク録音・WAV保存
  transcriber.py        Whisper文字起こし
  diarizer.py           pyannote.audio話者識別
  merger.py             結果統合（話者割り当て）
  exporter.py           TXT / CSV出力
  worker.py             解析ワーカースレッド
  gui.py                メインウィンドウ（PySide6）
tests/                  ユニットテスト
```
