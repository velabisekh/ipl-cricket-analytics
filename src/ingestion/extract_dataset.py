
import csv
from pathlib import Path

import pandas as pd

from parse_match_info import parse_match_info


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "raw" / "cricsheet_ipl"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

MATCHES_OUTPUT = OUTPUT_DIR / "matches.csv"
BALL_OUTPUT = OUTPUT_DIR / "ball_by_ball.csv"


MATCH_COLUMNS = [
    "match_id",
    "season",
    "match_date",
    "venue",
    "city",
    "team1",
    "team2",
    "toss_winner",
    "toss_decision",
    "winner",
    "result",
    "player_of_match",
    "source_file",
]

BALL_COLUMN_MAPPING = {
    "match_id": "match_id",
    "season": "season",
    "start_date": "match_date",
    "innings": "innings",
    "ball": "ball",
    "actual_delivery": "actual_delivery",
    "batting_team": "batting_team",
    "bowling_team": "bowling_team",
    "striker": "striker",
    "non_striker": "non_striker",
    "bowler": "bowler",
    "runs_off_bat": "runs_off_bat",
    "extras": "extras",
    "wides": "wides",
    "noballs": "noballs",
    "byes": "byes",
    "legbyes": "legbyes",
    "penalty": "penalty",
    "wicket_type": "wicket_type",
    "player_dismissed": "player_out",
}

BALL_COLUMNS = list(BALL_COLUMN_MAPPING.values()) + ["source_file"]


def extract_match_metadata():
    info_files = sorted(DATA_DIR.glob("*_info.csv"))

    with open(MATCHES_OUTPUT, "w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=MATCH_COLUMNS)
        writer.writeheader()

        for file_path in info_files:
            match = parse_match_info(file_path)
            writer.writerow(match)

    print(f"Match metadata extracted: {len(info_files)}")


def extract_ball_by_ball():
    ball_files = sorted(
        file for file in DATA_DIR.glob("*.csv")
        if not file.name.endswith("_info.csv")
        and file.stem != "all_matches"
    )

    total_deliveries = 0

    for index, file_path in enumerate(ball_files):
        df = pd.read_csv(file_path, dtype={"ball": "string"})

        df = df.rename(columns=BALL_COLUMN_MAPPING)

        df["source_file"] = file_path.name

        df = df[BALL_COLUMNS]

        df.to_csv(
            BALL_OUTPUT,
            mode="w" if index == 0 else "a",
            header=(index == 0),
            index=False,
        )

        total_deliveries += len(df)

    print(f"Ball-by-ball files processed: {len(ball_files)}")
    print(f"Total deliveries extracted: {total_deliveries}")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Starting Cricsheet dataset extraction...")

    extract_match_metadata()
    extract_ball_by_ball()

    print("\nExtraction completed successfully.")
    print(f"Matches output: {MATCHES_OUTPUT}")
    print(f"Ball-by-ball output: {BALL_OUTPUT}")


if __name__ == "__main__":
    main()

