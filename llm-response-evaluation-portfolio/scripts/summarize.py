"""Validate evaluation records and summarize scores (Python 3)."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean

PATH = Path(__file__).resolve().parents[1] / 'data' / 'evaluations.csv'
DIMENSIONS = ('instruction_following', 'accuracy', 'relevance', 'clarity')
REQUIRED = ('id', 'category', 'prompt', 'response', *DIMENSIONS, 'rationale')


def main():
    with PATH.open(encoding='utf-8', newline='') as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(REQUIRED):
            raise ValueError('Unexpected CSV columns')
        rows = list(reader)
    if not rows:
        raise ValueError('Dataset is empty')
    seen = set()
    groups = defaultdict(list)
    for line, row in enumerate(rows, start=2):
        if None in row or any(not row.get(key) or not row[key].strip() for key in REQUIRED):
            raise ValueError(f'Missing or extra fields at line {line}')
        if row['id'] in seen:
            raise ValueError(f'Duplicate ID at line {line}')
        seen.add(row['id'])
        scores = {}
        for dimension in DIMENSIONS:
            score = int(row[dimension])
            if not 1 <= score <= 5:
                raise ValueError(f'Invalid score at line {line}: {dimension}')
            scores[dimension] = score
        groups[row['category']].append(scores)
    print(f'Validated {len(rows)} examples')
    for category, records in [('Overall', [r for group in groups.values() for r in group]), *sorted(groups.items())]:
        print(f'\n{category} (n={len(records)})')
        for dimension in DIMENSIONS:
            print(f'  {dimension}: {mean(r[dimension] for r in records):.2f}')


if __name__ == '__main__':
    main()
