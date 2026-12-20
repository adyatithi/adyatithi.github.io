"""Tests for build_content.py, on one real adyatithi entry (zrIvinAyaka-caturthI) in both of the
formats adyatithi has used: TOML (to jyotisham/adyatithi b3f6ee0) and Hugo-style Markdown (from
8ff2918, its content branch).

  pip install pytest indic_transliteration && python -m pytest scripts

A change to either format that this script reads wrongly, or a data dir it cannot read at all,
must fail here instead of quietly rewriting (or deleting) content/festivals/.
"""
import shutil
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_content  # noqa: E402

FIXTURES = HERE / "fixtures"


def _page(out: Path) -> str:
    pages = list(out.glob("*.md"))
    assert len(pages) == 1, pages
    return pages[0].read_text(encoding="utf-8")


def test_toml_entry_becomes_a_page(tmp_path):
    out = tmp_path / "festivals"
    assert build_content.build(FIXTURES / "toml", None, out_dir=out) == 1
    page = _page(out)
    assert 'id = "zrIvinAyaka-caturthI"' in page
    assert 'source_path = "devatA/gaNapati/lunar_month/tithi/06/04/zrIvinAyaka-caturthI.toml"' in page
    # The taxonomy is derived from the timing: Bhādrapada (lunar month 6), śukla caturthī.
    assert "month = [" in page and "tithi = [" in page
    assert "शिवा शान्ता सुखा राजंश्चतुर्थी त्रिविधा स्मृता" in page  # shlokas
    assert "Bhavishya Puranam" in page  # references


def test_markdown_entry_gives_the_same_page_as_toml(tmp_path):
    pages = {}
    for fmt in ("toml", "md"):
        out = tmp_path / fmt
        assert build_content.build(FIXTURES / fmt, None, out_dir=out) == 1
        pages[fmt] = _page(out)
    assert 'source_path = "devatA/gaNapati/lunar_month/tithi/06/04/zrIvinAyaka-caturthI.md"' in pages["md"]

    def norm(page: str) -> str:
        # Only the file's own path differs; the TOML kept a trailing space on some shloka lines.
        page = page.replace("zrIvinAyaka-caturthI.toml", "zrIvinAyaka-caturthI.md")
        return "\n".join(line.rstrip() for line in page.splitlines())

    assert norm(pages["md"]) == norm(pages["toml"])


def test_markdown_sections():
    doc = build_content.parse_markdown(
        '+++\nid = "x"\n[timing]\nanga_type = "tithi"\n+++\n\n## Timing\nprose\n\n'
        "## Description (en)\nLine one.  \nLine two.\n\n### A sub-heading\nMore.\n\n"
        "## Shlokas\nपङ्क्तिः।  \nअन्या॥  \n\n"
        "## References\n\n### Primary\n- P one\n- P two\n\n### Secondary\n- S one\n\n"
        "## Comments\n- not used\n")
    assert doc["id"] == "x" and doc["timing"]["anga_type"] == "tithi"
    assert doc["description"]["en"] == "Line one.  \nLine two.\n\n### A sub-heading\nMore."  # break kept
    assert doc["shlokas"] == "पङ्क्तिः।\nअन्या॥"
    assert doc["references_primary"] == ["P one", "P two"]
    assert doc["references_secondary"] == ["S one"]


def test_unreadable_data_is_refused_and_pages_kept(tmp_path):
    out = tmp_path / "festivals"
    out.mkdir()
    (out / "existing.md").write_text("+++\n+++\n", encoding="utf-8")
    data = tmp_path / "data" / "devatA" / "x"
    data.mkdir(parents=True)
    (data / "_index.md").write_text('+++\ntitle = "x"\n+++\n', encoding="utf-8")
    (data / "broken.md").write_text("no front matter\n", encoding="utf-8")
    with pytest.raises(build_content.SourceError, match="no festival entry"):
        build_content.build(tmp_path / "data", None, out_dir=out)
    assert (out / "existing.md").exists()


def test_far_fewer_pages_is_refused_unless_forced(tmp_path):
    out = tmp_path / "festivals"
    out.mkdir()
    for i in range(10):
        (out / f"old-{i}.md").write_text("+++\n+++\n", encoding="utf-8")
    with pytest.raises(build_content.SourceError, match="--force"):
        build_content.build(FIXTURES / "toml", None, out_dir=out)
    assert len(list(out.glob("*.md"))) == 10
    assert build_content.build(FIXTURES / "toml", None, out_dir=out, force=True) == 1
    assert len(list(out.glob("*.md"))) == 1


def test_dry_run_writes_nothing(tmp_path):
    out = tmp_path / "festivals"
    assert build_content.build(FIXTURES / "toml", None, out_dir=out, dry_run=True) == 1
    assert not out.exists() or not list(out.glob("*.md"))


def test_note_opening_a_line_does_not_end_the_front_matter(tmp_path):
    # adyatithi writes inline notes as '+++(…)+++'; Hugo ends front matter at a line opening '+++'.
    text = 'पङ्क्तिः॥\n+++(a note, with "quotes" and a \\ backslash)+++\nअन्या॥'
    field = build_content.toml_multiline(text)
    assert not any(line.startswith("+++") for line in field.splitlines())
    import tomllib
    assert tomllib.loads(f"shlokas = {field}")["shlokas"] == text + "\n"  # as for ''' strings
