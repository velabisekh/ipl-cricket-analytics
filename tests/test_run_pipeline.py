
from unittest.mock import MagicMock, patch

import pytest

from src.pipeline import run_pipeline


@pytest.fixture
def sample_step():
    return {
        "name": "Dataset Validation",
        "command": ["python", "validate_dataset.py"],
    }


def test_run_step_success_with_audit(sample_step):
    audit_connection = MagicMock()
    process_result = MagicMock(returncode=0)

    with (
        patch(
            "src.pipeline.run_pipeline.subprocess.run",
            return_value=process_result,
        ) as mock_run,
        patch(
            "src.pipeline.run_pipeline.start_step_audit",
        ) as mock_start,
        patch(
            "src.pipeline.run_pipeline.finish_step_audit",
        ) as mock_finish,
    ):
        run_pipeline.run_step(
            sample_step,
            "TEST-RUN-001",
            audit_connection,
        )

    mock_run.assert_called_once()
    mock_start.assert_called_once()
    mock_finish.assert_called_once()

    assert mock_finish.call_args.args[3] == "SUCCESS"


def test_run_step_failure_records_failed_status(sample_step):
    audit_connection = MagicMock()
    process_result = MagicMock(returncode=7)

    with (
        patch(
            "src.pipeline.run_pipeline.subprocess.run",
            return_value=process_result,
        ),
        patch(
            "src.pipeline.run_pipeline.start_step_audit",
        ) as mock_start,
        patch(
            "src.pipeline.run_pipeline.finish_step_audit",
        ) as mock_finish,
    ):
        with pytest.raises(
            RuntimeError,
            match="exit code 7",
        ):
            run_pipeline.run_step(
                sample_step,
                "TEST-RUN-002",
                audit_connection,
            )

    mock_start.assert_called_once()
    mock_finish.assert_called_once()

    assert mock_finish.call_args.args[3] == "FAILED"
    assert "exit code 7" in mock_finish.call_args.args[6]


def test_run_step_audit_start_failure_prevents_execution(sample_step):
    audit_connection = MagicMock()

    with (
        patch(
            "src.pipeline.run_pipeline.subprocess.run",
        ) as mock_run,
        patch(
            "src.pipeline.run_pipeline.start_step_audit",
            side_effect=RuntimeError("Audit insert failed"),
        ),
    ):
        with pytest.raises(
            RuntimeError,
            match="Audit insert failed",
        ):
            run_pipeline.run_step(
                sample_step,
                "TEST-RUN-003",
                audit_connection,
            )

    mock_run.assert_not_called()



def test_run_step_failed_audit_update_preserves_original_error(
    sample_step,
):
    audit_connection = MagicMock()
    process_result = MagicMock(returncode=7)

    with (
        patch(
            "src.pipeline.run_pipeline.subprocess.run",
            return_value=process_result,
        ),
        patch(
            "src.pipeline.run_pipeline.start_step_audit",
        ),
        patch(
            "src.pipeline.run_pipeline.finish_step_audit",
            side_effect=RuntimeError("Audit update failed"),
        ) as mock_finish,
    ):
        with pytest.raises(
            RuntimeError,
            match="exit code 7",
        ):
            run_pipeline.run_step(
                sample_step,
                "TEST-RUN-004",
                audit_connection,
            )

    mock_finish.assert_called_once()

    assert mock_finish.call_args.args[3] == "FAILED"
    assert "exit code 7" in mock_finish.call_args.args[6]
