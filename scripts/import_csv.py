import csv
import sys
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.database import Base, SessionLocal, engine
from app.models import Evaluation

CSV_PATH = ROOT / "data" / "evaluations.csv"
Base.metadata.create_all(bind=engine)

def main():
    db = SessionLocal()
    imported = 0
    try:
        with CSV_PATH.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                sample_id = f"sample-{row['id']}"
                if db.get(Evaluation, sample_id):
                    continue
                record = Evaluation(
                    id=sample_id,
                    category=row["category"],
                    prompt=row["prompt"],
                    response=row["response"],
                    instruction_following=int(row["instruction_following"]),
                    accuracy=int(row["accuracy"]),
                    relevance=int(row["relevance"]),
                    clarity=int(row["clarity"]),
                    rationale=row["rationale"],
                )
                db.add(record)
                imported += 1
        db.commit()
        print(f"Imported {imported} new sample evaluations.")
    finally:
        db.close()

if __name__ == "__main__":
    main()
