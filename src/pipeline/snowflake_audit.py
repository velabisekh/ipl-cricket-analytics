
import logging
from pathlib import Path

import snowflake.connector
from dotenv import dotenv_values


PROJECT_ROOT = Path(__file__).resolve().parents[2]
logger = logging.getLogger(__name__)


def create_audit_connection():
    """Create a connection to the Snowflake AUDIT schema."""

    config = dotenv_values(PROJECT_ROOT / ".env")

    required = [
        "SNOWFLAKE_ACCOUNT",
        "SNOWFLAKE_USER",
        "SNOWFLAKE_PASSWORD",
        "SNOWFLAKE_WAREHOUSE",
        "SNOWFLAKE_DATABASE",
        "SNOWFLAKE_ROLE",
    ]

    missing = [
        key for key in required
        if not config.get(key)
    ]

    if missing:
        raise ValueError(
            f"Missing Snowflake settings: {missing}"
        )

    return snowflake.connector.connect(
        account=config["SNOWFLAKE_ACCOUNT"],
        user=config["SNOWFLAKE_USER"],
        password=config["SNOWFLAKE_PASSWORD"],
        warehouse=config["SNOWFLAKE_WAREHOUSE"],
        database=config["SNOWFLAKE_DATABASE"],
        schema="AUDIT",
        role=config["SNOWFLAKE_ROLE"],
        login_timeout=20,
    )


def start_step_audit(
    connection,
    pipeline_run_id,
    step_name,
    started_at,
):
    """Insert a STARTED audit record."""

    sql = """
        INSERT INTO AUDIT.PIPELINE_EXECUTION_LOG (
            PIPELINE_RUN_ID,
            STEP_NAME,
            STATUS,
            STARTED_AT
        )
        VALUES (%s, %s, %s, %s)
    """

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                sql,
                (
                    pipeline_run_id,
                    step_name,
                    "STARTED",
                    started_at,
                ),
            )

        connection.commit()

        logger.info(
            "Audit STARTED recorded: %s",
            step_name,
        )

    except Exception:
        connection.rollback()
        logger.exception(
            "Failed to insert STARTED audit record: %s",
            step_name,
        )
        raise


def finish_step_audit(
    connection,
    pipeline_run_id,
    step_name,
    status,
    ended_at,
    duration_seconds,
    error_message=None,
):
    """Update the audit record with its final status."""

    if status not in ("SUCCESS", "FAILED"):
        raise ValueError(
            "Final status must be SUCCESS or FAILED"
        )

    sql = """
        UPDATE AUDIT.PIPELINE_EXECUTION_LOG
        SET
            STATUS = %s,
            ENDED_AT = %s,
            DURATION_SECONDS = %s,
            ERROR_MESSAGE = %s
        WHERE PIPELINE_RUN_ID = %s
          AND STEP_NAME = %s
          AND STATUS = 'STARTED'
    """

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                sql,
                (
                    status,
                    ended_at,
                    duration_seconds,
                    error_message[:2000] if error_message else None,
                    pipeline_run_id,
                    step_name,
                ),
            )

            updated_rows = cursor.rowcount

        if updated_rows != 1:
            raise RuntimeError(
                f"Expected to update one audit record for "
                f"{step_name}, but updated {updated_rows}"
            )

        connection.commit()

        logger.info(
            "Audit %s recorded: %s",
            status,
            step_name,
        )

    except Exception:
        connection.rollback()
        logger.exception(
            "Failed to finalize audit record: %s",
            step_name,
        )
        raise
