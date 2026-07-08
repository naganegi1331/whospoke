import csv

from whospoke.exporter import save_csv, save_txt, to_display_text
from whospoke.models import Utterance

UTTERANCES = [
    Utterance(start=0.0, end=4.21, speaker="Speaker A", text="こんにちは"),
    Utterance(start=4.22, end=6.55, speaker="Speaker B", text="こんにちは"),
]


def test_to_display_text():
    text = to_display_text(UTTERANCES)
    assert text == "Speaker A\nこんにちは\n\nSpeaker B\nこんにちは"


def test_save_txt(tmp_path):
    path = tmp_path / "out.txt"
    save_txt(UTTERANCES, path)
    content = path.read_text(encoding="utf-8")
    assert "[00:00.00 - 00:04.21] Speaker A" in content
    assert "こんにちは" in content


def test_save_csv_matches_spec_format(tmp_path):
    path = tmp_path / "out.csv"
    save_csv(UTTERANCES, path)
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    assert rows[0] == ["開始", "終了", "話者", "発言"]
    assert rows[1] == ["00:00.00", "00:04.21", "Speaker A", "こんにちは"]
    assert rows[2] == ["00:04.22", "00:06.55", "Speaker B", "こんにちは"]


def test_save_csv_has_bom_for_excel(tmp_path):
    path = tmp_path / "out.csv"
    save_csv(UTTERANCES, path)
    assert path.read_bytes().startswith(b"\xef\xbb\xbf")
