"""Tests for the Ghost Score."""

from repo_ghost.scorer import calculate_ghost_score, measure_source_text, risk_level_for


def test_high_dependents_and_high_churn_is_ghost() -> None:
    result = calculate_ghost_score(
        {
            "commit_count": 25,
            "num_dependents": 15,
            "days_since_last_change": 30,
            "lines_of_code": 350,
            "comment_ratio": 0.01,
            "num_authors": 5,
        }
    )
    assert result.score >= 70
    assert result.risk_level == "GHOST"
    assert "many-dependents" in result.reason_tags
    assert "high-churn" in result.reason_tags


def test_dependents_and_churn_alone_score_27() -> None:
    result = calculate_ghost_score(
        {"commit_count": 20, "num_dependents": 6, "lines_of_code": 100, "comment_ratio": 0.3, "has_docstring": True}
    )
    assert result.score == 27
    assert result.risk_level == "SAFE"


def test_models_like_file_scores_ghost() -> None:
    result = calculate_ghost_score(
        {
            "num_dependents": 24,
            "lines_of_code": 900,
            "comment_ratio": 0.0,
            "has_docstring": False,
            "func_class_count": 25,
            "is_central": True,
        }
    )
    assert result.score >= 85
    assert result.risk_level == "GHOST"


def test_small_entry_point_scores_under_20() -> None:
    result = calculate_ghost_score(
        {
            "num_dependents": 0,
            "lines_of_code": 50,
            "comment_ratio": 0.0,
            "has_docstring": False,
            "is_entry_point": True,
        }
    )
    assert result.score < 20
    assert result.risk_level == "SAFE"


def test_linear_dependents_24_scores_higher_than_20() -> None:
    s24 = calculate_ghost_score({"num_dependents": 24, "lines_of_code": 100, "has_docstring": True}).score
    s20 = calculate_ghost_score({"num_dependents": 20, "lines_of_code": 100, "has_docstring": True}).score
    assert s24 > s20


def test_empty_file_scores_low() -> None:
    result = calculate_ghost_score(
        {
            "commit_count": 0,
            "num_dependents": 0,
            "days_since_last_change": 0,
            "lines_of_code": 0,
            "comment_ratio": 0.0,
            "num_authors": 0,
        }
    )
    assert result.score < 40
    assert result.risk_level == "SAFE"
    assert result.reason_tags == ()


def test_score_never_exceeds_100() -> None:
    result = calculate_ghost_score(
        {
            "commit_count": 999,
            "num_dependents": 999,
            "days_since_last_change": 9999,
            "lines_of_code": 99999,
            "comment_ratio": 0.0,
            "num_authors": 99,
        }
    )
    assert result.score == 100
    assert 0 <= result.score <= 100


def test_missing_values_count_as_zero() -> None:
    assert calculate_ghost_score({}).score == 0


def test_imported_by_list_is_accepted() -> None:
    result = calculate_ghost_score({"imported_by": ["a.py", "b.py", "c.py", "d.py", "e.py"]})
    assert "many-dependents" in result.reason_tags


def test_old_but_used_needs_three_dependents() -> None:
    two = calculate_ghost_score({"days_since_last_change": 400, "num_dependents": 2})
    three = calculate_ghost_score({"days_since_last_change": 400, "num_dependents": 3})
    assert "old-but-used" not in two.reason_tags
    assert "old-but-used" in three.reason_tags


def test_risk_levels() -> None:
    assert risk_level_for(100) == "GHOST"
    assert risk_level_for(70) == "GHOST"
    assert risk_level_for(69) == "RISKY"
    assert risk_level_for(40) == "RISKY"
    assert risk_level_for(39) == "SAFE"
    assert risk_level_for(0) == "SAFE"


def test_measure_source_counts_comments_and_docstrings() -> None:
    source = '"""Module doc."""\n\n# a comment\nx = 1  # inline\ny = 2\n'
    metrics = measure_source_text(source)
    assert metrics.lines_of_code == 4
    assert metrics.comment_ratio == 0.75


def test_measure_empty_source() -> None:
    metrics = measure_source_text("")
    assert metrics.lines_of_code == 0
    assert metrics.comment_ratio == 0.0