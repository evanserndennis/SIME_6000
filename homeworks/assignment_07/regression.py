import pandas as pd
import statsmodels.api as sm
from statsmodels.regression.linear_model import RegressionResults


def fit(x: pd.DataFrame, y: pd.Series,
        constant: bool = True) -> RegressionResults:
    if constant:
        x = sm.add_constant(x)
    return sm.OLS(y, x).fit()

def eliminate(x: pd.DataFrame, y: pd.Series,
              alpha: float = 0.05) -> RegressionResults:
    constant = True
    model = fit(x, y, constant)
    while True:
        worst = model.pvalues.idxmax()
        if model.pvalues[worst] <= alpha:
            return model
        if worst == 'const':
            if x.empty:
                return model
            constant = False
        else:
            x = x.drop(columns=worst)
        model = fit(x, y, constant)