"""Build the offline HTML from the fitted model and fictional sample."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")



import math
import run


def bundle():
    path = ROOT / "snapshots.csv"
    (_, X, y), (ids, U, v), (test, T, z) = run.prepare(path)
    model = run.train(X, y)
    maxima = {}
    for (project, _), error in zip(ids, abs(v - model.predict(U))):
        maxima[project] = max(float(error), maxima.get(project, 0))
    rank = min(len(maxima), math.ceil(0.8 * (len(maxima) + 1)))
    reports = [dict(id=name, date=str(date), x=features.tolist(), y=float(target))
               for (name, date), features, target in zip(test, T, z)]
    return dict(trees=[export_tree(t.tree_) for t in model.estimators_],
                width=sorted(maxima.values())[rank - 1], reports=reports,
                low=X.min(axis=0).tolist(), high=X.max(axis=0).tolist())


def export_tree(tree):
    # Branch = [feature, threshold, right child]. Left child is the next index.
    # Leaf = predicted days. Export no individual training records.
    return [[int(tree.feature[i]), float(tree.threshold[i]), int(right)]
            if right >= 0 else float(tree.value[i, 0, 0])
            for i, right in enumerate(tree.children_right)]



def build():
    # Keep data separate from executable code, including when names contain HTML.
    payload = json.dumps(bundle(), ensure_ascii=True, allow_nan=False, separators=(",", ":"))
    page = read("web/template.html").replace("/*STYLE*/", read("web/style.css"))
    page = page.replace("/*SCRIPT*/", read("web/model.js") + "\n" + read("web/app.js"))
    page = page.replace("/*SAMPLE*/", payload.replace("<", r"\u003c"))
    target = ROOT / "docs" / "index.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    build()
