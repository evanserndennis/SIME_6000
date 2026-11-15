from dataclasses import dataclass

import numpy as np
import statsmodels.api as sm
from data import Team


@dataclass
class Fit:
    slope: float
    intercept: float
    r_squared: float
    slope_p_value: float
    intercept_p_value: float
    f_statistic: float
    f_p_value: float
    residuals: np.ndarray
    fitted: np.ndarray


def fit(x: np.ndarray, y: np.ndarray) -> Fit:
    model = sm.OLS(y, sm.add_constant(x)).fit()
    return Fit(
        slope=model.params[1],
        intercept=model.params[0],
        r_squared=model.rsquared,
        slope_p_value=model.pvalues[1],
        intercept_p_value=model.pvalues[0],
        f_statistic=model.fvalue,
        f_p_value=model.f_pvalue,
        residuals=model.resid,
        fitted=model.fittedvalues,
    )


def fit_all(
        teams: dict[str, Team], x_attr: str, y_attr: str) -> dict[str, Fit]:
    return {name: fit(getattr(team, x_attr), getattr(team, y_attr))
            for name, team in teams.items()}
