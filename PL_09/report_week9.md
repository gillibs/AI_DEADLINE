# Learning house values

## Prediction problem and submitted model

HouseAI predicts a USD house value from eight supplied housing features, then uses those predictions to select purchases under a budget. A decision tree models nonlinear feature interactions. The submitted tree has max_depth=8, min_samples_leaf=8 and random_state=42. These settings constrain tree complexity, but no tuning study is claimed. The audit compares it with a training-mean dummy predictor, ordinary linear regression and a 100-tree random forest with random_state=42 and n_jobs=1.

Each split uses 11,002 training rows and 2,751 validation rows from the supplied 13,753-row CSV. Split seeds are 42 and 7. Models see identical splits within each seed. The validation data are not an untouched final test set, because these results inform the analysis. No external market data were collected, and the exact original data provenance is not documented in the repository.

![Figure 4. Mean absolute error on held-out public rows. MAE = mean absolute difference between predicted and observed USD value.](pl09_mae.png)
Figure 4. Mean absolute error on held-out public rows. MAE = mean absolute difference between predicted and observed USD value.

| Model | MAE seed 42 (USD) | MAE seed 7 (USD) |
|---|---|---|
| Mean baseline | 76,364.45 | 77,636.32 |
| Linear regression | 46,857.74 | 47,009.56 |
| Submitted tree | 39,111.96 | 40,578.51 |
| Random forest | 31,513.12 | 31,583.81 |

Random Forest has the lowest prediction error on both splits. The attached Week 9 evaluator matches the repository source and data after line-ending normalisation. Its separate seed-42 run reproduced a rounded MAE of USD 39,112, 60/60 valid portfolios and 2.83% mean ROI. The full rules file referenced in the script was absent.

# Budgeted purchase decisions

## Purchase policy and matched simulated markets

The common policy sorts listings by predicted value minus asking price, considers only positive estimated profits, and buys a listing if it fits within the remaining budget. Asking prices come from the supplied simulator: rounded true value times a lognormal markup. For each split the audit generates 20 markets of 400 validation listings, then evaluates budgets of USD 1m, 3m and 10m. Markets are reused across models within the split. Every one of the 480 model-market-budget portfolios passed validation.

![Figure 5. Mean local ROI across 20 markets x 3 budgets per model and split. ROI = 100 x realised profit / total available budget.](pl09_roi.png)
Figure 5. Mean local ROI across 20 markets x 3 budgets per model and split. ROI = 100 x realised profit / total available budget.

Linear regression leads ROI at seed 42 (3.8015%), while Random Forest leads at seed 7 (4.2647%). The submitted tree achieves 2.8295% and 2.9879%. A lower MAE does not necessarily maximise this decision metric: the chosen subset depends on the pattern of prediction errors and available prices. The simple average across budgets weights each run equally, not by capital invested. The 60 runs per model/split are not 60 independent train-test splits.

## Feasibility is different from optimal purchase selection

A constructed counterexample demonstrates a limitation of greedy absolute-profit ordering. With budget 10, asking prices [6,5,5] and predictions [16,14,14], greedy buying selects the first house for estimated profit 10. Selecting houses 2 and 3 gives profit 18 within the same budget. This is a mathematical example, not a new measured property-market result.

Budget constraints and duplicate checks prevent invalid portfolios, but estimated positive profit can still produce realised losses. The simulator derives prices from true values and does not model financing, transaction costs or future price changes. These are educational simulations. Improvements include a budget optimiser, a profit-per-cost comparison, uncertainty-aware selection, and a separate final test protocol with more split seeds.

## Reproduction

Run these commands from the repository root with Python 3.10+.

```text
python -m pip install -r PL_09/requirements.txt
python PL_09/HouseAI.py --seed 42
python PL_09/benchmark.py
```

The packaged [model results](results_local_models.csv) and [portfolio results](results_local_markets.csv) also include the training-mean baseline. The [seed 42 evaluator output](evaluation_seed42.txt) records a separate run. The data are the same supplied CSV used by the original implementation.
