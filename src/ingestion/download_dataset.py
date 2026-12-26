
from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile

URL = "https://cricsheet.org/downloads/ipl_male_csv2.zip"

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
ZIP_PATH = RAW_DIR / "ipl_male_csv2.zip"
EXTRACT_DIR = RAW_DIR / "cricsheet_ipl"

def download_dataset():
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    print("Downloading IPL dataset...")

    urlretrieve(URL, ZIP_PATH)

    print(f"Downloaded: {ZIP_PATH}")

    EXTRACT_DIR.mkdir(parents=True, exist_ok=True)

    with ZipFile(ZIP_PATH, "r") as zip_file:
        zip_file.extractall(EXTRACT_DIR)

    print("Dataset extracted successfully.")
    print(f"Extracted location: {EXTRACT_DIR}")

if __name__ == "__main__":
    download_dataset()

