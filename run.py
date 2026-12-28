"""Predict remaining calendar days with a separate project-level calibration sample."""
import argparse, csv, json, math
from pathlib import Path
from datetime import date
from collections import defaultdict
import numpy as np
from sklearn.ensemble import RandomForestRegressor
R = Path(__file__).resolve().parent

def train(X, y):
    return RandomForestRegressor(n_estimators=200, min_samples_leaf=3, random_state=47).fit(X, y)

def prepare(path):
    groups = defaultdict(list)
    with path.open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            cutoff, plan, finish = [date.fromisoformat(row[k]) for k in ('cutoff', 'planned_finish', 'actual_finish')]
            if finish <= cutoff:
                raise ValueError('Finished project at forecast date')
            features = [(plan - cutoff).days] + [float(row[k]) for k in ('progress_pct', 'recent_output_pct_per_week', 'open_actions', 'lost_days_last_30')]
            if not np.isfinite(features).all():
                raise ValueError('Invalid observation')
            groups[row['project']].append((cutoff, features, (finish - cutoff).days, finish))
    if len(groups) < 40:
        raise ValueError('Use at least 40 distinct completed projects')
    ids = sorted(groups, key=lambda k: min((x[0] for x in groups[k])))
    n = len(ids)
    train = ids[:int(0.6 * n)]
    cal = ids[int(0.6 * n):int(0.8 * n)]
    test = ids[int(0.8 * n):]
    for earlier, later in [(train, cal), (cal, test)]:
        if max((r[3] for k in earlier for r in groups[k])) >= min((r[0] for k in later for r in groups[k])):
            raise ValueError('A prior cohort label was unavailable at forecast time. Adjust split or purge overlaps.')

    def pack(subset):
        rows = [(k, *r) for k in subset for r in groups[k]]
        return ([(r[0], r[1]) for r in rows], np.array([r[2] for r in rows]), np.array([r[3] for r in rows]))
    return (pack(train), pack(cal), pack(test))

def metrics(y, yp):
    return {'MAE_days': round(float(abs(y - yp).mean()), 2), 'RMSE_days': round(float(np.sqrt(np.mean((y - yp) ** 2))), 2), 'bias_days': round(float(np.mean(yp - y)), 2)}

def evaluate(path):
    (a, X, y), (b, U, v), (c, T, z) = prepare(path)
    rf = train(X, y)
    # Each calibration project supplies its largest absolute error across snapshots.
    scores = defaultdict(float)
    for (name, _), err in zip(b, abs(v - rf.predict(U))):
        scores[name] = max(scores[name], float(err))
    q = sorted(scores.values())[min(len(scores), math.ceil(0.8 * (len(scores) + 1))) - 1]
    pred = rf.predict(T)
    base = np.maximum(0, T[:, 0])
    ok = abs(z - pred) <= q
    whole = defaultdict(list)
    for (k, _), yes in zip(c, ok):
        whole[k].append(bool(yes))
    stats = {'projects_train_calibrate_test': [len(set((k for k, _ in s))) for s in (a, b, c)], 'plan': metrics(z, base), 'forest': metrics(z, pred), 'half_width_days': round(q, 2), 'snapshot_coverage': round(float(ok.mean()), 3), 'whole_project_coverage': round(sum(map(all, whole.values())) / len(whole), 3)}
    with (R / 'predictions.csv').open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['project', 'as_of', 'plan_days', 'prediction_days', 'low_days', 'high_days', 'observed_days', 'covered'])
        for (k, t), p, m, target, flag in zip(c, base, pred, z, ok):
            w.writerow([k, t, int(p), round(m, 1), math.floor(max(0, m - q)), math.ceil(m + q), target, bool(flag)])
    (R / 'scores.json').write_text(json.dumps(stats, indent=2))
    return stats
if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('data', type=Path, nargs='?', default=R / 'snapshots.csv')
    print(json.dumps(evaluate(ap.parse_args().data), indent=2))
