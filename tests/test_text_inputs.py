"""Input provenance and common units of speech annotation (#5, #6, #20, #46)."""
import pytest

from text_metrics import Text, DefaultResourcePool
from text_metrics.metrics.disfluencies import MeanDisf, MeanEmpty, Repetition


@pytest.mark.parametrize("from_file", [False, True])
def test_read_revision_from_the_requested_path(tmp_path, from_file):
    raw, revised = "Um só.", "Ação agora.\nOutra frase."
    original, revision = tmp_path / "raw", tmp_path / "revised"
    original.write_text(raw, encoding="latin1")
    revision.write_text(revised, encoding="latin1")
    kwargs = {"filepath": original} if from_file else {"content": raw}
    t = Text(revised_filepath=revision, encoding="latin1", **kwargs)
    ref = Text(raw, revised_content=revised)
    assert t.raw_content == ref.raw_content == raw
    assert t.revised_content == ref.revised_content == revised
    assert t.paragraphs == ref.paragraphs == ["Ação agora.", "Outra frase."]


def load_pair(tmp_path, s, revised="Rui ficou."):
    path = tmp_path / "test.xml"
    path.write_text(
        "<texts><text><meta type='id'>A</meta><raw-content>" + s +
        "</raw-content><revised-content>" + revised + "</revised-content></text></texts>",
        encoding="utf8")
    parsed, = Text.load_xml(str(path))
    assert parsed.meta["id"] == "A"
    return parsed, Text(s, revised_content=revised, raw_as_xml=True)


def test_annotated_fragment_and_document_have_identical_provenance(tmp_path):
    pool = DefaultResourcePool()
    for t in load_pair(tmp_path, "Rui <empty>é</empty> <disf>ah ah</disf> ficou."):
        assert [w.text for w in t.meta["empty"]] == ["é"]
        assert [w.text for w in t.meta["disf"]] == ["ah ah"]
        assert t.paragraphs == ["Rui ficou."]
        assert pool.raw_words(t) == ["Rui", "é", "ah", "ah", "ficou."]
        assert MeanEmpty().value_for_text(t, pool) == 1 / 5
        assert MeanDisf().value_for_text(t, pool) == 2 / 5


@pytest.mark.parametrize("label,metric", [("disf", MeanDisf), ("empty", MeanEmpty)])
@pytest.mark.parametrize("words", ["eu ((pausa 5 segundos)) eu", "eu\teu", "eu:::eu", "eu\neu"])
def test_same_speech_unit_for_numerator_and_denominator(tmp_path, words, label, metric):
    pool = DefaultResourcePool()
    for t in load_pair(tmp_path, "<{0}>{1}</{0}> voltei".format(label, words)):
        assert pool.raw_words(t) == ["eu", "eu", "voltei"]
        assert metric().value_for_text(t, pool) == 2 / 3


@pytest.mark.parametrize("sample,expected", [
    ("<disf>já já já</disf> ficou", 0),
    ("já já já ficou", 2 / 4),
    ("já já <disf>foi foi</disf> já já", 2 / 6),
    ("já <disf>foi foi</disf> já", 0),
    ("<disf>já</disf> <disf>já</disf> já", 2 / 3),
    ("<empty>já já</empty> ficou", 1 / 3),
])
def test_ignore_only_pairs_inside_the_same_disfluency(tmp_path, sample, expected):
    for t in load_pair(tmp_path, sample):
        assert Repetition().value_for_text(t) == expected
