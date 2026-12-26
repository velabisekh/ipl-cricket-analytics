from unittest.mock import MagicMock

import pytest

from src.pipeline.snowflake_audit import (
    start_step_audit,
    finish_step_audit,
)


@pytest.fixture
def mock_connection():
    connection = MagicMock()
    cursor = MagicMock()

    connection.cursor.return_value.__enter__.return_value = cursor

    return connection, cursor


def test_start_step_audit_success(mock_connection):
    connection, cursor = mock_connection

    start_step_audit(
        connection,
        "TEST-RUN-001",
        "Dataset Validation",
        None,
    )

    cursor.execute.assert_called_once()
    connection.commit.assert_called_once()
    connection.rollback.assert_not_called()


def test_start_step_audit_failure_rolls_back(mock_connection):
    connection, cursor = mock_connection
    cursor.execute.side_effect = RuntimeError("Insert failed")

    with pytest.raises(RuntimeError, match="Insert failed"):
        start_step_audit(
            connection,
            "TEST-RUN-002",
            "Dataset Validation",
            None,
        )

    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()


def test_finish_step_audit_success(mock_connection):
    connection, cursor = mock_connection
    cursor.rowcount = 1

    finish_step_audit(
        connection,
        "TEST-RUN-003",
        "Dataset Validation",
        "SUCCESS",
        None,
        1.5,
    )

    cursor.execute.assert_called_once()
    connection.commit.assert_called_once()
    connection.rollback.assert_not_called()


def test_finish_step_audit_failure_rolls_back(mock_connection):
    connection, cursor = mock_connection
    cursor.execute.side_effect = RuntimeError("Update failed")

    with pytest.raises(RuntimeError, match="Update failed"):
        finish_step_audit(
            connection,
            "TEST-RUN-004",
            "Dataset Validation",
            "FAILED",
            None,
            1.5,
            "Simulated failure",
        )

    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()


def test_finish_step_audit_unexpected_rowcount_rolls_back(mock_connection):
    connection, cursor = mock_connection
    cursor.rowcount = 0

    with pytest.raises(RuntimeError, match="updated 0"):
        finish_step_audit(
            connection,
            "TEST-RUN-005",
            "Dataset Validation",
            "SUCCESS",
            None,
            1.5,
        )

    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()


def test_finish_step_audit_rejects_invalid_status(mock_connection):
    connection, cursor = mock_connection

    with pytest.raises(ValueError, match="Final status"):
        finish_step_audit(
            connection,
            "TEST-RUN-006",
            "Dataset Validation",
            "STARTED",
            None,
            1.5,
        )

    cursor.execute.assert_not_called()
    connection.commit.assert_not_called()
