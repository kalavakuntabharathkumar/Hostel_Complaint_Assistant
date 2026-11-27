"""Evaluate manually labelled clips. CSV columns: audio_path,expected_category."""
import argparse, csv, os
from pathlib import Path
from dotenv import load_dotenv
from services.transcription import transcribe_audio
from services.classification import classify_complaint

load_dotenv()
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_file", help="CSV with audio_path and expected_category columns")
    args = parser.parse_args()
    total = correct = 0
    with open(args.csv_file, newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            path = Path(row["audio_path"])
            if not path.exists():
                print(f"Skipping missing clip: {path}"); continue
            transcript = transcribe_audio(str(path))
            result = classify_complaint(transcript)
            expected = row["expected_category"].strip()
            matched = result["category"] == expected
            total += 1; correct += int(matched)
            print(f"{path.name}: expected={expected} predicted={result['category']} {'OK' if matched else 'MISS'}")
    if total:
        print(f"Category accuracy: {correct}/{total} ({correct/total:.1%})")
    else:
        print("No clips were evaluated.")
if __name__ == "__main__": main()
