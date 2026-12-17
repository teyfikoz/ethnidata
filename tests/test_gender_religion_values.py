"""predict_gender / predict_religion must only return real labels.

Part of the bundled database has gender/source/religion values shifted between
columns (e.g. gender='olympics', religion='F'); those values must be ignored.
"""
import sqlite3

from ethnidata import EthniData

RELIGIONS = {"Christianity", "Islam", "Hinduism", "Buddhism", "Judaism", "Sikhism"}


def _db(tmp_path, rows):
    path = tmp_path / "t.db"
    conn = sqlite3.connect(path)
    conn.execute(
        "CREATE TABLE names (name TEXT, name_type TEXT, country_code TEXT, region TEXT,"
        " language TEXT, religion TEXT, gender TEXT, source TEXT)"
    )
    conn.executemany("INSERT INTO names VALUES (?,?,?,?,?,?,?,?)", rows)
    conn.commit()
    conn.close()
    return EthniData(db_path=str(path))


def test_gender_ignores_misplaced_source_values(tmp_path):
    ed = _db(tmp_path, [
        ("alex", "first", "USA", "Americas", "English", None, "olympics", "Christianity"),
        ("alex", "first", "BRA", "Americas", "Portuguese", None, "olympics", "Christianity"),
        ("alex", "first", "GBR", "Europe", "English", None, "M", "x"),
        ("sam", "first", "USA", "Americas", "English", None, "phone_dir", "x"),
    ])
    r = ed.predict_gender("Alex")
    assert r["gender"] == "M"
    assert r["distribution"] == {"M": 1.0}
    assert ed.predict_gender("Sam")["gender"] is None


def test_religion_ignores_misplaced_gender_values(tmp_path):
    ed = _db(tmp_path, [
        ("fatima", "first", "SAU", "Asia", "Arabic", "Islam", None, "x"),
        ("fatima", "first", "EGY", "Africa", "Arabic", "F", "olympics", "Islam"),
    ])
    r = ed.predict_religion("Fatima")
    assert r["religion"] == "Islam"
    assert [t["religion"] for t in r["top_religions"]] == ["Islam"]


def test_bundled_db_returns_only_valid_labels():
    ed = EthniData()
    for name in ["Alex", "Kim", "Maria", "Carlos"]:
        assert ed.predict_gender(name)["gender"] in ("M", "F", None)
    for name in ["Fatima", "David", "Mohammed"]:
        r = ed.predict_religion(name)
        assert r["religion"] in RELIGIONS | {None}
        assert all(t["religion"] in RELIGIONS for t in r["top_religions"])
