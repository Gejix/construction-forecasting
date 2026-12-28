# Construction Forecasting

[**Open the working demo ↗**](https://gejix.github.io/GeraldJuwah-Portfolio/demos/construction-forecasting.html) · [HTML file](docs/index.html) · [More engineering tools](https://gejix.github.io/GeraldJuwah-Portfolio/#projects)

Adjust a progress report and compare the estimated days remaining with the current programme. Check the error on held-out projects.

How many calendar days remain at the date of a progress report? I built this follow-up to my MSc in Applied Data Science at Teesside University to test that question for project controls teams. This experiment uses simulated projects and a new evaluation design. It makes no claims about performance on live projects.

## Reproducible follow-up

Run **python run.py** on [snapshots.csv](snapshots.csv). The file contains 150 invented projects, each with three progress dates. **python simulate.py** regenerates it from a fixed seed and replaces that file. Outputs are [predictions.csv](predictions.csv) and [scores.json](scores.json).

1. The only features are planned days remaining, reported completion percentage, recent production per week, open actions and lost days during the previous 30 days. Actual finish is held back as the label. Use contemporaneous weather observations or archived forecasts only.
2. The earliest 90 projects train the random forest. The following 30 set an interval width. The latest 30 provide a held-out test. The script checks that the earlier labels were available before the next cohort started reporting.
3. On the calibration group, take each project’s worst absolute error across its three reports. Use the 25th smallest of 30 maxima for the nominal 80% project interval. This gives about ±27.04 days, clipped at zero and rounded outwards for display. Coverage uses unrounded limits. Future projects may follow a different distribution.
4. On 90 synthetic test reports the plan baseline MAE is 39.30 days and the forest MAE is 9.66 days. RMSE is 44.25 and 12.36 respectively. Every report was covered on 27 of 30 projects. The simulator generates slippage by design, which favours a model that learns delays. This exercise verifies the method and cannot demonstrate real predictive skill or a gain over the thesis.

## A useful next experiment

Obtain permission to use archived schedule snapshots with stable project IDs. Freeze a forecast date before joining status updates. Compare the current plan, a simple productivity extrapolation and a tree model. Report median and mean absolute error by early, middle and late delivery, signed bias, interval width, coverage and late-project recall. Publish the data dictionary, split logic and model limitations. Record when a planner actually changes a decision and why.

[GAO Schedule Assessment Guide](https://www.gao.gov/assets/gao-16-89g.pdf) · [GroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html). Grouping alone cannot enforce the chronological boundary in this experiment.

## Rebuild the browser version

The browser uses the bundled fictional examples and runs inference locally. Edits last until reset or reload. The Python workflow processes files. Changes to a local dataset require rebuilding the browser example.

Use Python 3.12 and the packages in [requirements.txt](requirements.txt).

```bash
python -m pip install -r requirements.txt
python -m unittest discover -v
python build_demo.py
```

Open `docs/index.html` directly. It includes the model, sample and interface. The portfolio hosts a copy of this file. See [web](web) for readable source.

For an independent check of the bundled model and its sample predictions, run `node test_browser.cjs` with Node.js 20 or newer.
