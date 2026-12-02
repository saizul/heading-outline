import io
import json

from heading_outline.cli import main


def test_tree_output(tmp_path, capsys):
    f = tmp_path / "a.html"
    f.write_text("<title>x</title><h1>A</h1><h2>B</h2>")
    assert main([str(f), "--tree"]) == 0
    out = capsys.readouterr().out
    assert "H1 A" in out and "  H2 B" in out


def test_error_and_json(tmp_path, capsys):
    f = tmp_path / "b.html"
    f.write_text("<title>x</title><h2>B</h2>")
    assert main([str(f), "--json"]) == 1
    assert json.loads(capsys.readouterr().out)[str(f)]["errors"] == 1


def test_strict(tmp_path):
    f = tmp_path / "c.html"
    f.write_text("<title>x</title><h1>A</h1><h3>C</h3>")
    assert main([str(f)]) == 0
    assert main([str(f), "--strict"]) == 1


def test_stdin_and_missing(monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO("<title>x</title><h1>A</h1>"))
    assert main(["-"]) == 0
    assert main(["/nonexistent/x.html"]) == 2


def test_directory_scan(tmp_path, capsys):
    (tmp_path / "docs").mkdir()
    (tmp_path / "a.html").write_text("<title>x</title><h1>A</h1>")
    (tmp_path / "docs" / "b.htm").write_text("<title>x</title><h2>B</h2>")
    assert main([str(tmp_path)]) == 1
    out = capsys.readouterr().out
    assert "a.html" in out and "b.htm" in out
