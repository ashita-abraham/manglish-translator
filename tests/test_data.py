import pytest

from manglish.data import load_test_set

HEADER = "id,manglish,english,english_alt,category,verified\n"


def write(tmp_path, body):
    path = tmp_path / "test.csv"
    path.write_text(HEADER + body, encoding="utf-8")
    return path


def test_unverified_rows_are_skipped_by_default(tmp_path):
    path = write(tmp_path, "1,nale varumo?,Will you come?,,question,yes\n"
                           "2,chaya kudicho?,Had tea?,,question,no\n")
    assert [e.id for e in load_test_set(path)] == ["1"]
    assert len(load_test_set(path, include_unverified=True)) == 2


def test_alternate_translation_is_optional(tmp_path):
    path = write(tmp_path, "1,a,one,uno,question,yes\n2,b,two,,question,yes\n")
    assert [e.references for e in load_test_set(path)] == [("one", "uno"), ("two",)]


@pytest.mark.parametrize("body, message", [
    ("1,,x,,question,yes\n", "required"),
    ("1,a,x,,poetry,yes\n", "unknown category"),
    ("1,a,x,,question,maybe\n", "yes or no"),
    ("1,a,x,,question,yes\n1,b,y,,question,yes\n", "duplicate id"),
    ("1,a,x,,question,yes\n2,A,y,,question,yes\n", "duplicate sentence"),
])
def test_bad_rows_are_rejected(tmp_path, body, message):
    with pytest.raises(ValueError, match=message):
        load_test_set(write(tmp_path, body))


def test_repo_test_set_is_valid():
    assert load_test_set("data/test_set.csv", include_unverified=True)
