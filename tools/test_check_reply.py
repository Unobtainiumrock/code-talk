from pathlib import Path

from check_reply import check, main, parse_blocks

REPO = Path(__file__).resolve().parent.parent
FENCE = "```"


def reply(*blocks: str, prose: str = "") -> str:
    return prose + "\n\n" + "\n\n".join(f"{FENCE}python\n{body}\n{FENCE}" for body in blocks)


def test_marked_talk_blocks_pass():
    report = check(reply("# ~talk\nyield to(you)", "# ~talk: branch point\nyou.decide({})"))
    assert (report["blocks"], report["talk"], report["problems"]) == (2, 2, [])


def test_talk_marker_may_be_followed_by_a_label_or_a_note():
    report = check(reply("# ~talk: slice 1, ledger\nx = 1",
                         "# ~talk  (= us thinking in code; never ran)\ny = 2"))
    assert (report["talk"], report["problems"]) == (2, [])
    assert check(reply("# ~talkative\nx = 1"))["unmarked"] == 1     # a word that merely starts with it


def test_unmarked_block_is_a_problem():
    report = check(reply("# ~talk\nx = 1", "def looks_real(): ..."))
    assert report["unmarked"] == 1
    assert "no ~talk, ~real or ~ran marker" in report["problems"][0]


def test_marker_must_be_the_first_line():
    report = check(reply("x = 1\n# ~talk"))
    assert report["unmarked"] == 1


def test_other_comment_syntaxes_count():
    text = "\n\n".join([
        f"{FENCE}ts\n// ~talk\nawait handBack(you);\n{FENCE}",
        f"{FENCE}sql\n-- ~talk\nSELECT 1;\n{FENCE}",
        f"{FENCE}html\n<!-- ~talk -->\n<p>hi</p>\n{FENCE}",
        f"~~~text\n# ~ran: make test\nok\n~~~",
    ])
    report = check(text)
    assert (report["talk"], report["ran"], report["problems"]) == (3, 1, [])


def test_real_and_ran_need_an_argument():
    report = check(reply("# ~real\nx = 1", "# ~ran\nok"))
    assert len(report["problems"]) == 2


def test_real_block_must_exist_and_match_the_file(tmp_path):
    (tmp_path / "money.py").write_text("class Money:\n    amount: int\n    currency: str\n")
    excerpt = reply("# ~real: money.py\n    amount: int\n    currency: str")
    retold = reply("# ~real: money.py\n    amount: float")
    missing = reply("# ~real: ledger.py\nclass Ledger: ...")

    assert check(excerpt, tmp_path)["problems"] == []
    assert "not a contiguous excerpt" in check(retold, tmp_path)["problems"][0]
    assert "does not exist" in check(missing, tmp_path)["problems"][0]
    assert check(missing)["problems"] == []          # without a root, the disk is not consulted


def test_real_marker_may_carry_a_note_after_the_path(tmp_path):
    (tmp_path / "money.py").write_text("class Money:\n    amount: int\n    currency: str\n")
    noted = reply("# ~real: money.py  (lines 2-3 of 3)\n    amount: int\n    currency: str")
    report = check(noted, tmp_path)
    assert report["real_paths"] == ["money.py"]
    assert report["problems"] == []


def test_code_share_counts_text_inside_blocks():
    mostly_prose = reply("# ~talk\nx", prose="word " * 200)
    assert check(mostly_prose)["code_share"] < 0.05
    assert check(reply("# ~talk\n" + "x = 1\n" * 50))["code_share"] > 0.9


def test_longer_fence_can_hold_a_shorter_one():
    text = "````markdown\n# ~talk\n```python\nnot a new block\n```\n````"
    assert len(parse_blocks(text)) == 1


def test_cli_exit_status(tmp_path, capsys):
    good = tmp_path / "good.md"
    good.write_text(reply("# ~talk\nyield to(you)"))
    bad = tmp_path / "bad.md"
    bad.write_text(reply("yield to(you)"))
    assert main([str(good)]) == 0
    assert main([str(bad)]) == 1
    assert main([str(good), "--min-code-share", "0.99"]) == 1
    capsys.readouterr()


def test_the_example_session_obeys_its_own_rules():
    session = REPO / "skills" / "code-talk" / "references" / "example-session.md"
    report = check(session.read_text(), REPO)
    assert report["problems"] == []
    assert (report["real"], report["ran"], report["unmarked"]) == (2, 1, 0)
