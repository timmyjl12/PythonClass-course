"""Grader for 000.03 · Git & GitHub basics."""


def test_is_good_commit_message(ex):
    assert ex.is_good_commit_message("Add order total calculation") is True
    assert (
        ex.is_good_commit_message("Fix discount rounding\n\nUse Decimal for cent precision.")
        is True
    )


def test_is_good_commit_message__invalid(ex):
    assert ex.is_good_commit_message("") is False, "empty message should be rejected"
    assert ex.is_good_commit_message("Add feature.") is False, (
        "summary should not end with a period"
    )
    assert ex.is_good_commit_message("x" * 73) is False, (
        "summary over 72 characters should be rejected"
    )
    assert ex.is_good_commit_message("Line one\nLine two") is False, (
        "a blank line is required between summary and body"
    )


def test_is_good_commit_message__exact_72(ex):
    assert ex.is_good_commit_message("a" * 72) is True


def test_parse_status_porcelain(ex):
    sample = "M  app.py\n?? notes.txt\n?? todo.md\nA  new.py\n"
    assert ex.parse_status_porcelain(sample) == {
        "M": ["app.py"],
        "??": ["notes.txt", "todo.md"],
        "A": ["new.py"],
    }


def test_parse_status_porcelain__empty(ex):
    assert ex.parse_status_porcelain("") == {}
    assert ex.parse_status_porcelain("   \n\n") == {}


def test_should_ignore(ex):
    patterns = ["*.pyc", ".venv/", "build/", "secret.env"]
    assert ex.should_ignore("app.pyc", patterns) is True
    assert ex.should_ignore("src/utils.pyc", patterns) is True
    assert ex.should_ignore(".venv/lib/site.py", patterns) is True
    assert ex.should_ignore("build/site/index.html", patterns) is True
    assert ex.should_ignore("secret.env", patterns) is True
    assert ex.should_ignore("src/app.py", patterns) is False


def test_should_ignore__comments_and_windows_slashes(ex):
    patterns = ["# comment", "", "*.log", "tmp/"]
    assert ex.should_ignore("logs\\debug.log", patterns) is True
    assert ex.should_ignore("tmp\\cache.json", patterns) is True
    assert ex.should_ignore("# comment", patterns) is False
