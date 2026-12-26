import os
import sys
import argparse
import subprocess
import logging
import uuid
import traceback

from pathlib import Path
from datetime import datetime, timezone

from src.pipeline.snowflake_audit import (
    create_audit_connection,
    start_step_audit,
    finish_step_audit,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "pipeline.log"


def configure_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(),
        ],
        force=True,
    )


logger = logging.getLogger(__name__)


PIPELINE_STEPS = [
    {
        "name": "Dataset Download",
        "command": [
            sys.executable,
            str(PROJECT_ROOT / "src/ingestion/download_dataset.py"),
        ],
    },
    {
        "name": "Dataset Extraction",
        "command": [
            sys.executable,
            str(PROJECT_ROOT / "src/ingestion/extract_dataset.py"),
        ],
    },
    {
        "name": "Dataset Validation",
        "command": [
            sys.executable,
            str(PROJECT_ROOT / "src/ingestion/validate_dataset.py"),
        ],
    },
    {
        "name": "Snowflake Raw Loading",
        "command": [
            sys.executable,
            str(PROJECT_ROOT / "src/ingestion/load_to_snowflake.py"),
        ],
    },
]


def run_step(step, pipeline_run_id, audit_connection=None):

    step_name = step["name"]
    started_at = datetime.now(timezone.utc).replace(tzinfo=None)

    print(f"\n{'=' * 60}", flush=True)
    print(f"STARTING: {step_name}", flush=True)
    print(f"{'=' * 60}", flush=True)

    logger.info(
        "Starting step: %s | Run ID: %s",
        step_name,
        pipeline_run_id,
    )

    if audit_connection:
        start_step_audit(
            audit_connection,
            pipeline_run_id,
            step_name,
            started_at,
        )

    try:
        env = os.environ.copy()
        existing_pythonpath = env.get("PYTHONPATH", "")

        env["PYTHONPATH"] = (
            str(PROJECT_ROOT)
            if not existing_pythonpath
            else f"{PROJECT_ROOT}{os.pathsep}{existing_pythonpath}"
        )

        result = subprocess.run(
            step["command"],
            cwd=PROJECT_ROOT,
            env=env,
            check=False,
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"{step_name} failed with exit code "
                f"{result.returncode}"
            )

        ended_at = datetime.now(timezone.utc).replace(tzinfo=None)
        duration = (ended_at - started_at).total_seconds()

        if audit_connection:
            finish_step_audit(
                audit_connection,
                pipeline_run_id,
                step_name,
                "SUCCESS",
                ended_at,
                duration,
            )

        logger.info(
            "Step completed successfully: %s",
            step_name,
        )

        print(f"\nCOMPLETED: {step_name}", flush=True)

    except Exception as error:

        ended_at = datetime.now(timezone.utc).replace(tzinfo=None)
        duration = (ended_at - started_at).total_seconds()

        logger.exception(
            "Error while executing step: %s",
            step_name,
        )

        if audit_connection:
            try:
                finish_step_audit(
                    audit_connection,
                    pipeline_run_id,
                    step_name,
                    "FAILED",
                    ended_at,
                    duration,
                    str(error),
                )
            except Exception:
                logger.exception(
                    "Failed to record FAILED audit status for: %s",
                    step_name,
                )

        raise


def main():

    parser = argparse.ArgumentParser(
        description="IPL Cricket Analytics Pipeline"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Display pipeline steps without executing them",
    )

    parser.add_argument(
        "--skip-download",
        action="store_true",
        help="Skip dataset download",
    )

    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Run dataset validation only",
    )

    parser.add_argument(
        "--enable-audit",
        action="store_true",
        help="Enable Snowflake pipeline execution auditing",
    )

    load_group = parser.add_mutually_exclusive_group()

    load_group.add_argument(
        "--load-to-snowflake",
        action="store_true",
        help="Explicitly enable Snowflake raw loading",
    )

    load_group.add_argument(
        "--skip-load",
        action="store_true",
        help="Skip Snowflake raw loading",
    )

    args = parser.parse_args()

    configure_logging()

    start_time = datetime.now(timezone.utc).replace(tzinfo=None)
    pipeline_run_id = str(uuid.uuid4())

    logger.info(
        "Pipeline started | Run ID: %s",
        pipeline_run_id,
    )

    selected_steps = PIPELINE_STEPS.copy()

    if args.validate_only:
        selected_steps = [
            step for step in PIPELINE_STEPS
            if step["name"] == "Dataset Validation"
        ]
    else:
        if args.skip_download:
            selected_steps = [
                step for step in selected_steps
                if step["name"] != "Dataset Download"
            ]

        if not args.load_to_snowflake or args.skip_load:
            selected_steps = [
                step for step in selected_steps
                if step["name"] != "Snowflake Raw Loading"
            ]

    print("\nIPL CRICKET ANALYTICS PIPELINE")
    print(f"Run ID: {pipeline_run_id}")
    print(f"Started at: {start_time}")

    if args.dry_run:
        print("\nDRY RUN MODE - No steps will be executed.")

        for index, step in enumerate(selected_steps, start=1):
            print(f"\n{index}. {step['name']}")
            print(f"   Command: {' '.join(step['command'])}")

        print("\nDRY RUN COMPLETED")

        logger.info(
            "Dry run completed. No pipeline steps were executed."
        )
        return

    audit_connection = None

    try:

        if args.enable_audit:
            print("\nConnecting to Snowflake audit schema...")
            audit_connection = create_audit_connection()
            logger.info("Snowflake audit connection established")

        for step in selected_steps:
            run_step(
                step,
                pipeline_run_id,
                audit_connection,
            )

        print("\nPIPELINE COMPLETED SUCCESSFULLY")
        logger.info("Pipeline completed successfully")

    except Exception as error:

        print(f"\nPIPELINE FAILED: {error}")
        logger.exception("Pipeline failed")

        sys.exit(1)

    finally:

        if audit_connection:
            try:
                audit_connection.close()
                logger.info("Snowflake audit connection closed")
            except Exception:
                logger.exception(
                    "Failed to close Snowflake audit connection"
                )

        end_time = datetime.now(timezone.utc).replace(tzinfo=None)
        duration = (end_time - start_time).total_seconds()

        print(f"\nFinished at: {end_time}")
        print(f"Duration: {duration:.3f} seconds")

        logger.info("Pipeline finished at: %s", end_time)
        logger.info("Pipeline duration: %.3f seconds", duration)


if __name__ == "__main__":
    main()
