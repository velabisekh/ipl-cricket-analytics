
import csv
from pathlib import Path


def parse_match_info(file_path: Path) -> dict:
    metadata = {}
    teams = []

    with open(file_path, newline="", encoding="utf-8") as file:
        reader = csv.reader(file)

        for row in reader:
            if not row:
                continue

            if row[0] == "info" and len(row) >= 3:
                key = row[1]
                value = row[2]

                if key == "team":
                    teams.append(value)

                elif key == "winner_runs":
                    metadata[key] = value

                elif key == "winner_wickets":
                    metadata[key] = value

                elif key not in metadata:
                    metadata[key] = value

    winner = metadata.get("winner", "")
    winner_runs = metadata.get("winner_runs")
    winner_wickets = metadata.get("winner_wickets")

    if winner_runs:
        result = f"{winner} won by {winner_runs} runs"
    elif winner_wickets:
        result = f"{winner} won by {winner_wickets} wickets"
    elif winner:
        result = f"{winner} won"
    else:
        result = metadata.get("result", "No result")

    return {
        "match_id": int(metadata.get("match_id", file_path.stem.replace("_info", ""))),
        "season": str(metadata.get("season", "")),
        "match_date": metadata.get("date", "").replace("/", "-"),
        "venue": metadata.get("venue", ""),
        "city": metadata.get("city", ""),
        "team1": teams[0] if len(teams) > 0 else "",
        "team2": teams[1] if len(teams) > 1 else "",
        "toss_winner": metadata.get("toss_winner", ""),
        "toss_decision": metadata.get("toss_decision", ""),
        "winner": winner,
        "result": result,
        "player_of_match": metadata.get("player_of_match", ""),
        "source_file": file_path.name,
    }


if __name__ == "__main__":
    data_dir = Path("data/raw/cricsheet_ipl")
    info_file = next(data_dir.glob("*_info.csv"))

    match = parse_match_info(info_file)

    for key, value in match.items():
        print(f"{key}: {value}")
