# Scoreline

Scoreline is a Flask demo that estimates a student's maths exam score from their reading score, writing score, and five profile fields. The form runs predictions with a saved scikit-learn preprocessor and model. Use **Load sample** to try it without entering personal information.

![Scoreline showing a sample prediction, the completed form, and model performance](docs/scoreline.png)

## Run locally

From the project directory, use Python 3.14. The dependency versions match the environment used to check the saved model.

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open [the local app](http://127.0.0.1:8000), choose **Load sample**, then select **Predict maths score**. The repository includes the model and preprocessor, so you can run the demo immediately after installing the dependencies.

## How it works

1. The training pipeline splits the included student performance dataset, imputes missing values, scales numerical features, and one-hot encodes categorical features.
2. The training script compares regressors and uses three-fold grid search for models with hyperparameters to tune. The saved estimator used by the demo is linear regression.
3. Flask validates the form and passes its values to the saved preprocessor and model. The result is shown to one decimal place.

## Model results

Both models below were evaluated on the same 200 rows from the project's 80/20 split. The two-score baseline was fitted on the training split using reading and writing scores only.

| Model | Test R² | Mean absolute error |
| --- | ---: | ---: |
| Saved linear regression with seven inputs | 0.880 | 4.21 points |
| Linear regression with reading and writing scores only | 0.683 | 7.35 points |

The course pipeline uses this test split to select the final model, so these scores are internal comparisons. The dataset includes demographic and socioeconomic fields. The model is an educational demo and should not be used to make decisions about students.

To rerun the course training pipeline, use `python -m src.components.data_ingestion`. This regenerates the split files, preprocessor, and model under `artifact/`, so the resulting metrics may differ.

## Credit

Based on the end-to-end machine learning project in Krish Naik's Data Science Bootcamp. Portfolio additions include the responsive Flask interface, sample flow, input validation, and comparison with a two-score baseline.
