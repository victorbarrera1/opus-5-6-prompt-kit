from opus_prompt_kit.cli import main


def test_list(capsys):
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    assert "research-focus" in out and "refusal-note" in out


def test_show_known_and_unknown(capsys):
    assert main(["show", "calculations"]) == 0
    assert "Source: https://platform.claude.com/docs/" in capsys.readouterr().out
    assert main(["show", "missing"]) == 2


def test_compose_with_base_file(tmp_path, capsys):
    base = tmp_path / "system.txt"
    base.write_text("You review contracts.")
    assert main(["compose", "full-detail", "visual-polish", "--base", str(base)]) == 0
    captured = capsys.readouterr()
    assert "You review contracts." in captured.out
    assert "Not in the system prompt" in captured.err


def test_relay_prints_json(capsys):
    assert main(["relay", "Deploy approved.", "--source", "app"]) == 0
    assert '"role": "system"' in capsys.readouterr().out


def test_check_flags_style_rules(tmp_path):
    good, bad = tmp_path / "good.txt", tmp_path / "bad.txt"
    good.write_text("Answer clearly.")
    bad.write_text("Drop grammar to save tokens.")
    assert main(["check", str(good)]) == 0
    assert main(["check", str(bad)]) == 1
