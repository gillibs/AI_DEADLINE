import argparse
import csv
from pathlib import Path

import numpy as np

from HouseAI import (
    BUDGETS, check_portfolio, choose_houses, load_training_data,
    make_market, portfolio_result, train_model,
)


def main():
    parser = argparse.ArgumentParser(description="Compare HouseAI models on the same simulated markets")
    parser.add_argument("--linear-only", action="store_true", help="Run the NumPy linear baseline without scikit-learn")
    args = parser.parse_args()

    X, y = load_training_data()
    rows = []
    for seed in (42, 7):
        if args.linear_only:
            order = np.random.RandomState(seed).permutation(len(X))
            split = int(np.ceil(0.2 * len(X)))
            validation, training = order[:split], order[split:]
            X_train, X_val = X.iloc[training], X.iloc[validation]
            y_train, y_val = y.iloc[training], y.iloc[validation]
            train = np.column_stack((np.ones(len(X_train)), X_train.to_numpy()))
            validate = np.column_stack((np.ones(len(X_val)), X_val.to_numpy()))
            coefficients = np.linalg.lstsq(train, y_train.to_numpy(), rcond=None)[0]
            predictions = {"Linear regression (NumPy)": validate @ coefficients}
        else:
            from sklearn.ensemble import RandomForestRegressor
            from sklearn.linear_model import LinearRegression
            from sklearn.model_selection import train_test_split

            X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=seed)
            models = {
                "Linear regression": LinearRegression().fit(X_train, y_train),
                "Submitted decision tree": train_model(X_train, y_train),
                "Random forest": RandomForestRegressor(
                    n_estimators=100, random_state=42, n_jobs=1,
                ).fit(X_train, y_train),
            }
            predictions = {name: model.predict(X_val) for name, model in models.items()}

        true_values = y_val.to_numpy()
        rng = np.random.default_rng(seed)
        markets = [make_market(true_values, rng) for _ in range(20)]
        for name, predicted in predictions.items():
            mae = np.mean(np.abs(true_values - predicted))
            roi_by_budget = []
            for budget in BUDGETS:
                roi_values = []
                for indices, asking in markets:
                    chosen = check_portfolio(choose_houses(predicted[indices], asking, budget), asking, budget)
                    result = portfolio_result(chosen, asking, true_values[indices], budget)
                    roi_values.append(result["roi"])
                roi_by_budget.append(float(np.mean(roi_values)))
            row = (seed, name, round(mae, 2), 60, *(round(roi, 4) for roi in roi_by_budget), round(float(np.mean(roi_by_budget)), 4))
            rows.append(row)
            print(row, flush=True)

    filename = "results_linear.csv" if args.linear_only else "results.csv"
    with Path(__file__).with_name(filename).open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["seed", "model", "mae_usd", "valid_runs", "roi_1m_pct", "roi_3m_pct", "roi_10m_pct", "mean_roi_pct"])
        writer.writerows(rows)


if __name__ == "__main__":
    main()
