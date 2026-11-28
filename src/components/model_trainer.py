import os
import sys
from dataclasses import dataclass

from catboost import CatBoostRegressor
from sklearn.ensemble import (
    AdaBoostRegressor,
    GradientBoostingRegressor,
    RandomForestRegressor,
)
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from sklearn.neighbors import KNeighborsRegressor
from sklearn.tree import DecisionTreeRegressor
from xgboost import XGBRegressor

from src.exceptions import CustomException
from src.logger import logging

from src.utils import save_object, evaluate_models

@dataclass
class ModelTrainerConfig:
    trained_model_file_path=os.path.join("artifact", "model.pkl")

class ModelTrainer:
    def __init__(self):
        self.model_trainer_config = ModelTrainerConfig()

    def initiate_model_trainer(self, train_array, test_array, preprocessor_path):
        try:
            logging.info("Splitting training and test input data")
            X_train,y_train,X_test,y_test=(
                train_array[:,:-1],
                train_array[:,-1],
                test_array[:,:-1],
                test_array[:,-1]
            )

            models = {
                "Random Forest": RandomForestRegressor(),
                "Decision Tree": DecisionTreeRegressor(),
                "Gradient Boosting": GradientBoostingRegressor(),
                "Linear Regression": LinearRegression(),
                "K-Neighbors Classifier": KNeighborsRegressor(),
                "XGBClassifier": XGBRegressor(),
                "CatBoosting Classifier": CatBoostRegressor(verbose=False),
                "AdaBoost Classifier": AdaBoostRegressor(),
            }

            estimator_counts = [8, 16, 32, 64, 128, 256]
            learning_rates = [0.1, 0.01, 0.05, 0.001]

            params = {
                "Random Forest": {"n_estimators": estimator_counts},
                "Decision Tree": {
                    "criterion": ["squared_error", "absolute_error", "poisson"],
                },
                "Gradient Boosting": {
                    "n_estimators": estimator_counts,
                    "subsample": [0.6, 0.7, 0.75, 0.8, 0.85, 0.9],
                    "learning_rate": learning_rates,
                },
                "Linear Regression": {},
                "K-Neighbors Classifier": {},
                "XGBClassifier": {
                    "n_estimators": estimator_counts,
                    "learning_rate": learning_rates,
                },
                "CatBoosting Classifier": {
                    "iterations": [30, 50, 100],
                    "depth": [6, 8, 10],
                    "learning_rate": [0.01, 0.05, 0.1],
                },
                "AdaBoost Classifier": {
                    "n_estimators": estimator_counts,
                    "learning_rate": [0.1, 0.01, 0.5, 0.001],
                },
            }

            model_report = evaluate_models(
                X_train=X_train,
                y_train=y_train,
                X_test=X_test,
                y_test=y_test,
                models=models,
                params=params
            )

            # To get best model score from dict
            best_model_score = max(sorted(model_report.values()))

            # To get best model name from dict
            best_model_name = list(model_report.keys())[
                list(model_report.values()).index(best_model_score)
            ]

            best_model = models[best_model_name]

            if best_model_score < 0.6:
                raise CustomException("No best model found", sys)

            logging.info("Best found model on both training and testing dataset")

            save_object(
                file_path=self.model_trainer_config.trained_model_file_path,
                obj=best_model
            )

            predicted = best_model.predict(X_test)

            r2_square = r2_score(y_test, predicted)
            return r2_square

        except Exception as e:
            raise CustomException(e, sys) from e
