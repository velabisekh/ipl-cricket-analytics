
import csv
from pathlib import Path
from datetime import datetime

from src.ingestion.parse_match_info import parse_match_info

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "raw" / "cricsheet_ipl"

REQUIRED_MATCH_FIELDS = [
    "match_id",
    "season",
    "match_date",
    "team1",
    "team2",
    "venue",
]

REQUIRED_BALL_COLUMNS = {
    "match_id",
    "season",
    "start_date",
    "innings",
    "ball",
    "batting_team",
    "bowling_team",
    "striker",
    "bowler",
    "runs_off_bat",
    "extras",
}


def validate_match_metadata(info_files):
    valid_matches = 0
    invalid_matches = []
    match_ids = set()

    for file_path in info_files:
        try:
            match = parse_match_info(file_path)

            missing_fields = [
                field for field in REQUIRED_MATCH_FIELDS
                if not match.get(field)
            ]

            if missing_fields:
                invalid_matches.append(
                    (file_path.name, f"Missing fields: {missing_fields}")
                )
                continue

            datetime.strptime(match["match_date"], "%Y-%m-%d")

            if match["match_id"] in match_ids:
                invalid_matches.append(
                    (file_path.name, "Duplicate match ID")
                )
                continue

            match_ids.add(match["match_id"])
            valid_matches += 1

        except Exception as error:
            invalid_matches.append((file_path.name, str(error)))

    return valid_matches, invalid_matches


def validate_ball_files(ball_files):
    valid_ball_files = 0
    invalid_ball_files = []

    for file_path in ball_files:
        try:
            with open(file_path, newline="", encoding="utf-8") as file:
                reader = csv.reader(file)
                header = next(reader)

            missing_columns = REQUIRED_BALL_COLUMNS - set(header)

            if missing_columns:
                invalid_ball_files.append(
                    (file_path.name, f"Missing columns: {missing_columns}")
                )
            else:
                valid_ball_files += 1

        except Exception as error:
            invalid_ball_files.append((file_path.name, str(error)))

    return valid_ball_files, invalid_ball_files


def main():
    info_files = list(DATA_DIR.glob("*_info.csv"))

    ball_files = [
        file for file in DATA_DIR.glob("*.csv")
        if not file.name.endswith("_info.csv")
        and file.stem != "all_matches"
    ]

    valid_matches, invalid_matches = validate_match_metadata(info_files)

    valid_ball_files, invalid_ball_files = validate_ball_files(ball_files)

    print("\n========== DATASET VALIDATION ==========")
    print(f"Metadata files found : {len(info_files)}")
    print(f"Valid matches        : {valid_matches}")
    print(f"Ball-by-ball files   : {len(ball_files)}")
    print(f"Valid ball files     : {valid_ball_files}")
    print(f"Invalid matches      : {len(invalid_matches)}")
    print(f"Invalid ball files   : {len(invalid_ball_files)}")

    if invalid_matches:
        print("\nSample invalid matches:")
        for item in invalid_matches[:10]:
            print(item)

    if invalid_ball_files:
        print("\nSample invalid ball files:")
        for item in invalid_ball_files[:10]:
            print(item)

    if (
        not info_files
        or not ball_files
        or invalid_matches
        or invalid_ball_files
    ):
        raise SystemExit(1)

    print("\nDataset validation completed successfully.")


if __name__ == "__main__":
    main()
