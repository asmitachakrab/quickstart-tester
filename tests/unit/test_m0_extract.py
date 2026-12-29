import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "evals" / "m0"))
import extract as X  # noqa: E402


def test_html_blocks_skip_copy_button_and_keep_prompts():
    html = '<pre><span class="gp">&gt;&gt;&gt; </span>x = 1<button class="copybtn">Copy</button>\n3</pre><p>no</p>'
    assert X.html_blocks(html) == [">>> x = 1\n3"]


def test_md_blocks_section_and_language_filter():
    md = "# T\n## Getting Started\n```shell\npip install foo\n```\n```rust\nlet x;\n```\n## Other\n```python\nprint(1)\n```\n"
    assert X.md_blocks(md, "Getting Started") == ["pip install foo"]
    assert len(X.md_blocks(md)) == 2  # rust fence excluded


def test_classify():
    assert X.classify(">>> 1+1\n2") == "repl"
    assert X.classify("In [1]: x = 1") == "repl"
    assert X.classify("$ pytest") == "shell"
    assert X.classify("pip install foo") == "shell"
    assert X.classify("# content of test_a.py\nx=1") == "file"
    assert X.classify("import os") == "python"


def test_ipython_examples():
    ex = X.ipython_examples("In [1]: a = (1,\n   ...:      2)\n\nIn [2]: a\nOut[2]: (1, 2)\n")
    assert ex[0][0].startswith("a = (1,") and ex[1] == ("a\n", "(1, 2)\n")


def test_shell_prompt_mode_collects_expected_output():
    c = X.parse_shell("$ pytest -q\n.   [100%]\n1 passed in 0.1s")
    assert c == [{"cmd": "pytest -q", "want": ".   [100%]\n1 passed in 0.1s"}]


def test_shell_plain_mode_and_continuation_and_comments():
    c = X.parse_shell("# comment\npip install a \\\n  b\n\npip list")
    assert [x["cmd"] for x in c] == ["pip install a b", "pip list"]


def test_skip_reasons():
    assert X.skip_reason_for_command("conda install foo")
    assert X.skip_reason_for_command("source .venv/bin/activate")
    assert X.skip_reason_for_command(".venv\\Scripts\\Activate.ps1")
    assert X.skip_reason_for_command("pip install foo") is None


def test_extract_steps_file_hint_and_coverage():
    blocks = ["async def app(): pass", ">>> 1\n1", "conda install x"]
    steps, skipped = X.extract_steps(blocks, "g0", {"file_hints": [{"contains": "async def app", "write_to": "main.py"}]})
    assert steps[0]["kind"] == "file" and steps[0]["path"] == "main.py"
    assert steps[1]["kind"] == "repl"
    assert skipped and skipped[0]["block"] == 2
    seen = {s["block"] for s in steps} | {s["block"] for s in skipped}
    assert seen == {0, 1, 2}  # every block accounted for


def test_pick_install_matches_package_not_pip_upgrade():
    steps = [{"kind": "shell", "cmd": "python3 -m pip install --upgrade pip", "id": "a"},
             {"kind": "shell", "cmd": "python3 -m pip install --upgrade Pillow", "id": "b"}]
    assert X.pick_install(steps, "pillow")["id"] == "b"
    assert X.pick_install(steps, "numpy") is None


def test_pick_install_normalises_dashes():
    s = [{"kind": "shell", "cmd": "pip install -U scikit-learn", "id": "x"}]
    assert X.pick_install(s, "scikit-learn")
    assert X.pick_install([{"kind": "shell", "cmd": "pip install python_dotenv", "id": "y"}], "python-dotenv")


def test_install_from_text():
    assert X.install_from_text("blah\n$ pip install pandas\nmore", "pandas") == "pip install pandas"


def test_error_signature_ignores_paths_numbers_addresses():
    a = X.error_signature("g0#1", "ValueError", "bad 12 at 0xdeadbeef in /home/u/x.py")
    b = X.error_signature("g0#1", "ValueError", "bad 99 at 0xabc in /tmp/y.py")
    assert a == b
    assert a != X.error_signature("g0#2", "ValueError", "bad 12")
