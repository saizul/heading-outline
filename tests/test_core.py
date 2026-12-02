import pytest

from heading_outline import outline


def codes(html, **kw):
    return [f.code for f in outline(html, **kw).findings]


GOOD = "<title>Guide</title><h1>Guide</h1><h2>Setup</h2><h3>Install</h3><h2>Usage</h2>"


def test_good_page():
    o = outline(GOOD)
    assert o.findings == [] and o.title == "Guide"
    assert [h.level for h in o.headings] == [1, 2, 3, 2]


def test_tree():
    assert outline(GOOD).tree() == "H1 Guide\n  H2 Setup\n    H3 Install\n  H2 Usage"


def test_no_headings():
    assert codes("<title>x</title><p>hi</p>") == ["no-headings"]


def test_no_h1():
    assert "no-h1" in codes("<title>x</title><h2>A</h2>")


def test_multiple_h1():
    html = "<title>x</title><h1>A</h1><h1>B</h1>"
    assert codes(html) == ["multiple-h1"]
    assert codes(html, allow_multiple_h1=True) == []


def test_h1_not_first():
    assert "h1-not-first" in codes("<title>x</title><h2>Nav</h2><h1>Main</h1>")


def test_skipped_level():
    assert codes("<title>x</title><h1>A</h1><h3>C</h3>") == ["skipped-level"]


def test_going_up_levels_is_fine():
    assert codes("<title>x</title><h1>A</h1><h2>B</h2><h3>C</h3><h2>D</h2>") == []


def test_empty_heading():
    assert "empty-heading" in codes("<title>x</title><h1>A</h1><h2>  </h2>")


def test_image_alt_counts_as_text():
    o = outline('<title>x</title><h1><img src="l.png" alt="Acme"></h1>')
    assert o.headings[0].text == "Acme" and o.findings == []


def test_nested_markup_text():
    o = outline("<title>x</title><h1>Hello <span>big</span>\n world</h1>")
    assert o.headings[0].text == "Hello big world"


def test_hidden_heading_ignored():
    o = outline('<title>x</title><h1>A</h1><h2 hidden>Secret</h2><h2 aria-hidden="true">B</h2>')
    assert [h.text for h in o.headings] == ["A"]


def test_script_content_ignored():
    o = outline("<title>x</title><h1>A<script>var h='<h2>';</script></h1>")
    assert o.headings[0].text == "A"


def test_long_heading():
    assert "long-heading" in codes("<title>x</title><h1>" + "word " * 20 + "</h1>")
    assert codes("<title>x</title><h1>" + "word " * 20 + "</h1>", max_length=200) == []


def test_duplicate_heading():
    assert "duplicate-heading" in codes("<title>x</title><h1>A</h1><h2>FAQ</h2><h2>faq</h2>")


def test_all_caps():
    assert "all-caps" in codes("<title>x</title><h1>A</h1><h2>FREQUENTLY ASKED QUESTIONS</h2>")


def test_missing_and_empty_title():
    assert "no-title" in codes("<h1>A</h1>")
    assert "empty-title" in codes("<title> </title><h1>A</h1>")


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 6])
def test_all_levels_parsed(n):
    o = outline(f"<h{n}>T</h{n}>")
    assert o.headings[0].level == n


def test_line_numbers_and_dict():
    o = outline("<title>x</title>\n<h1>A</h1>\n\n<h3>B</h3>")
    f = o.findings[0]
    assert f.line == 4 and "line 4" in str(f)
    assert o.as_dict()["warnings"] == 1


def test_aria_role_heading():
    o = outline('<title>x</title><h1>A</h1><div role="heading" aria-level="2">Pricing</div>')
    assert [(h.level, h.text) for h in o.headings] == [(1, "A"), (2, "Pricing")]


def test_aria_heading_default_level():
    o = outline('<title>x</title><h1>A</h1><span role="heading">Note</span>')
    assert o.headings[1].level == 2
