
import csv
from pathlib import Path
from unittest.mock import patch

import pytest

from src.ingestion.validate_dataset import (
    REQUIRED_MATCH_FIELDS,
    REQUIRED_BALL_COLUMNS,
    validate_match_metadata,
    validate_ball_files,
)


def create_info_file(tmp_path, name):
    return tmp_path / name


def test_validate_match_metadata_success(tmp_path):
    info_file = create_info_file(tmp_path, "match_info.csv")

    valid_match = {
        "match_id": "100",
        "season": "2020",
        "match_date": "2020-09-19",
        "team1": "Team A",
        "team2": "Team B",
        "venue": "Venue A",
    }

    with patch(
        "src.ingestion.validate_dataset.parse_match_info",
        return_value=valid_match,
    ):
        valid_count, invalid_matches = validate_match_metadata(
            [info_file]
        )

    assert valid_count == 1
    assert invalid_matches == []


def test_validate_match_metadata_missing_fields(tmp_path):
    info_file = create_info_file(tmp_path, "missing_info.csv")

    incomplete_match = {
        "match_id": "101",
        "season": "2020",
    }

    with patch(
        "src.ingestion.validate_dataset.parse_match_info",
        return_value=incomplete_match,
    ):
        valid_count, invalid_matches = validate_match_metadata(
            [info_file]
        )

    assert valid_count == 0
    assert len(invalid_matches) == 1
    assert "Missing fields" in invalid_matches[0][1]


def test_validate_match_metadata_invalid_date(tmp_path):
    info_file = create_info_file(tmp_path, "invalid_date_info.csv")

    invalid_match = {
        "match_id": "102",
        "season": "2020",
        "match_date": "invalid-date",
        "team1": "Team A",
        "team2": "Team B",
        "venue": "Venue A",
    }

    with patch(
        "src.ingestion.validate_dataset.parse_match_info",
        return_value=invalid_match,
    ):
        valid_count, invalid_matches = validate_match_metadata(
            [info_file]
        )

    assert valid_count == 0
    assert len(invalid_matches) == 1


def test_validate_match_metadata_duplicate_ids(tmp_path):
    file1 = create_info_file(tmp_path, "match1_info.csv")
    file2 = create_info_file(tmp_path, "match2_info.csv")

    duplicate_match = {
        "match_id": "103",
        "season": "2020",
        "match_date": "2020-09-19",
        "team1": "Team A",
        "team2": "Team B",
        "venue": "Venue A",
    }

    with patch(
        "src.ingestion.validate_dataset.parse_match_info",
        return_value=duplicate_match,
    ):
        valid_count, invalid_matches = validate_match_metadata(
            [file1, file2]
        )

    assert valid_count == 1
    assert len(invalid_matches) == 1
    assert "Duplicate match ID" in invalid_matches[0][1]


def test_validate_ball_file_success(tmp_path):
    ball_file = tmp_path / "valid_ball.csv"

    with ball_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(sorted(REQUIRED_BALL_COLUMNS))

    valid_count, invalid_files = validate_ball_files([ball_file])

    assert valid_count == 1
    assert invalid_files == []


def test_validate_ball_file_missing_columns(tmp_path):
    ball_file = tmp_path / "missing_columns.csv"

    with ball_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["match_id", "season", "innings"])

    valid_count, invalid_files = validate_ball_files([ball_file])

    assert valid_count == 0
    assert len(invalid_files) == 1
    assert "Missing columns" in invalid_files[0][1]


def test_validate_ball_file_empty_csv(tmp_path):
    ball_file = tmp_path / "empty.csv"
    ball_file.touch()

    valid_count, invalid_files = validate_ball_files([ball_file])

    assert valid_count == 0
    assert len(invalid_files) == 1


def test_validate_ball_file_missing_file(tmp_path):
    ball_file = tmp_path / "not_found.csv"

    valid_count, invalid_files = validate_ball_files([ball_file])

    assert valid_count == 0
    assert len(invalid_files) == 1

