def test_fails_on_purpose() -> None:
    raise AssertionError("Step 6 of F1: this pull request must not be mergeable")
