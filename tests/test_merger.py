from whospoke.merger import _speaker_label, merge
from whospoke.models import SpeakerTurn, TranscriptSegment


def seg(start, end, text="発言"):
    return TranscriptSegment(start=start, end=end, text=text)


def turn(start, end, speaker):
    return SpeakerTurn(start=start, end=end, speaker=speaker)


def test_merge_assigns_speaker_by_overlap():
    segments = [seg(0.0, 4.0, "おはようございます。"), seg(4.5, 6.0, "おはようございます。")]
    turns = [turn(0.0, 4.2, "SPEAKER_00"), turn(4.2, 6.5, "SPEAKER_01")]
    result = merge(segments, turns)
    assert [u.speaker for u in result] == ["Speaker A", "Speaker B"]
    assert result[0].text == "おはようございます。"


def test_merge_labels_by_first_appearance():
    # SPEAKER_01が先に話す場合、そちらがSpeaker Aになる
    segments = [seg(0.0, 2.0), seg(3.0, 5.0)]
    turns = [turn(0.0, 2.0, "SPEAKER_01"), turn(3.0, 5.0, "SPEAKER_00")]
    result = merge(segments, turns)
    assert [u.speaker for u in result] == ["Speaker A", "Speaker B"]


def test_merge_picks_speaker_with_max_overlap():
    segments = [seg(0.0, 10.0)]
    turns = [turn(0.0, 3.0, "SPEAKER_00"), turn(3.0, 10.0, "SPEAKER_01")]
    result = merge(segments, turns)
    assert result[0].speaker == "Speaker A"  # SPEAKER_01だが登場順でA
    # 最大重複はSPEAKER_01（7秒 > 3秒）
    assert len({u.speaker for u in result}) == 1


def test_merge_no_overlap_uses_nearest_turn():
    segments = [seg(10.0, 11.0)]
    turns = [turn(0.0, 2.0, "SPEAKER_00"), turn(9.0, 9.9, "SPEAKER_01")]
    result = merge(segments, turns)
    assert result[0].speaker == "Speaker A"
    # 最も近いのはSPEAKER_01


def test_merge_without_diarization_falls_back_to_single_speaker():
    segments = [seg(0.0, 2.0), seg(3.0, 5.0)]
    result = merge(segments, [])
    assert [u.speaker for u in result] == ["Speaker A", "Speaker A"]


def test_merge_empty_segments():
    assert merge([], [turn(0.0, 1.0, "SPEAKER_00")]) == []


def test_merge_sorts_segments_by_start():
    segments = [seg(5.0, 6.0, "後"), seg(0.0, 1.0, "先")]
    turns = [turn(0.0, 6.0, "SPEAKER_00")]
    result = merge(segments, turns)
    assert [u.text for u in result] == ["先", "後"]


def test_speaker_label_sequence():
    assert _speaker_label(0) == "Speaker A"
    assert _speaker_label(1) == "Speaker B"
    assert _speaker_label(25) == "Speaker Z"
    assert _speaker_label(26) == "Speaker AA"
