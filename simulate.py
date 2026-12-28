"""Synthetic as-of snapshots. No dissertation records or real clients."""
from pathlib import Path
from datetime import date, timedelta
import csv, random
R = Path(__file__).resolve().parent
rng = random.Random(477)
with (R / 'snapshots.csv').open('w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['project', 'cutoff', 'planned_finish', 'progress_pct', 'recent_output_pct_per_week', 'open_actions', 'lost_days_last_30', 'actual_finish'])
    for i in range(150):
        year = 2013 + i // 15
        start = date(year, 1, 1) + timedelta(days=rng.randrange(0, 50))
        plan = rng.randint(140, 212)
        planned = start + timedelta(days=plan)
        productivity = rng.uniform(0.72, 1.05)
        backlog = rng.randrange(15)
        lost = rng.randrange(7)
        actual = round(plan / productivity + backlog * 1.2 + lost * 2 + rng.gauss(0, 7))
        finish = start + timedelta(days=actual)
        for frac in [0.25, 0.5, 0.75]:
            done = round(plan * frac)
            now = start + timedelta(days=done)
            progress = round(min(94, max(1, (done * productivity - lost - 0.5 * backlog) * 100 / plan + rng.gauss(0, 2))), 1)
            rate = round(max(0.1, 700 * productivity / plan + rng.gauss(0, 0.25)), 2)
            w.writerow([f'NB-{i + 1:03}', now, planned, progress, rate, max(0, backlog + rng.randint(-2, 2)), max(0, lost + rng.randint(-1, 1)), finish])
