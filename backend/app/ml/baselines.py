from dataclasses import dataclass

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression


@dataclass
class BaselineModels:
    logistic: LogisticRegression
    random_forest: RandomForestClassifier


def build_models() -> BaselineModels:
    logistic = LogisticRegression(max_iter=500, multi_class="multinomial")
    random_forest = RandomForestClassifier(n_estimators=300, random_state=42)
    return BaselineModels(logistic=logistic, random_forest=random_forest)


def poisson_goal_probs(home_lambda: float, away_lambda: float, max_goals: int = 5) -> np.ndarray:
    home_goals = np.arange(0, max_goals + 1)
    away_goals = np.arange(0, max_goals + 1)
    home_probs = np.exp(-home_lambda) * np.power(home_lambda, home_goals) / np.array([np.math.factorial(g) for g in home_goals])
    away_probs = np.exp(-away_lambda) * np.power(away_lambda, away_goals) / np.array([np.math.factorial(g) for g in away_goals])
    return np.outer(home_probs, away_probs)
