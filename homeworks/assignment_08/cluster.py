import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from data import Data
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

K_VALUES = range(2, 9)
SEED = 42
_F_THRESHOLD = 0.2  # Same threshold from Assignment 05


def fit_labels(x: pd.DataFrame, k: int) -> np.ndarray:
    return KMeans(n_clusters=k, n_init=10, random_state=SEED).fit_predict(x)


def sweep_k(x: pd.DataFrame) -> tuple[list[float], list[float]]:
    inertias, silhouettes = [], []
    for k in K_VALUES:
        model = KMeans(n_clusters=k, n_init=10, random_state=SEED).fit(x)
        inertias.append(model.inertia_)
        silhouettes.append(silhouette_score(x, model.labels_))
    return inertias, silhouettes


def plot_sweep(
        inertias: list[float], silhouettes: list[float],
        title: str) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
    ax1.plot(K_VALUES, inertias, marker='o')
    ax1.set(title='Elbow (inertia)', xlabel='k', ylabel='inertia')
    ax2.plot(K_VALUES, silhouettes, marker='o')
    ax2.set(title='Silhouette', xlabel='k', ylabel='score')
    fig.suptitle(title)
    fig.tight_layout()


def plot_clusters(
        df: pd.DataFrame, xcol: str, ycol: str, labels: np.ndarray,
        title: str) -> None:
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.scatter(df[xcol], df[ycol], c=labels, cmap='tab10', s=12, alpha=0.7)
    ax.set(title=title, xlabel=xcol, ylabel=ycol)
    fig.tight_layout()


def run_analysis(
        crashes: Data, columns: list[str], xcol: str, ycol: str,
        title: str) -> None:
    x = crashes.get_scaled(columns)
    inertias, silhouettes = sweep_k(x)
    plot_sweep(inertias, silhouettes, title)
    k = K_VALUES[int(np.argmax(silhouettes))]
    labels = fit_labels(x, k)
    plot_clusters(crashes.df_clean.loc[x.index], xcol, ycol, labels,
                  f'{title} (k={k})')
    print(f'{title}: {len(x)} rows, best k={k},')
    print(f'silhouette={max(silhouettes):.3f}')


def equal_variances(a: pd.Series, b: pd.Series) -> bool:
    f_stat = a.var() / b.var()
    cdf = stats.f.cdf(f_stat, len(a) - 1, len(b) - 1)
    p_value = 2 * min(cdf, 1 - cdf)
    return bool(p_value > _F_THRESHOLD)


def helmet_t_test(crashes: Data) -> None:
    df = crashes.df_clean
    worn = df.loc[df['Person Helmet'] == 0, 'Crash Severity']
    not_worn = df.loc[df['Person Helmet'] == 1, 'Crash Severity']

    equal = equal_variances(worn, not_worn)
    result = stats.ttest_ind(worn, not_worn, equal_var=equal)

    kind = 'equal-variance' if equal else 'unequal-variance'
    print(f'Helmet worn: n={len(worn)}, mean severity={worn.mean():.3f}')
    print(f'Helmet not worn: n={len(not_worn)},')
    print(f'mean severity={not_worn.mean():.3f}')
    print(f'Variances treated as equal: {equal}, using {kind} t-test')
    print(f't={result.statistic:.3f}, p={result.pvalue:.4f}')


def main() -> None:
    crashes = Data()
    crashes.load()
    crashes.clean()

    run_analysis(crashes, ['Latitude', 'Longitude'],
                 'Longitude', 'Latitude', 'Location')

    run_analysis(crashes, ['Speed Limit', 'Hour'],
                 'Hour', 'Speed Limit', 'Speed and time of day')

    run_analysis(
        crashes,
        ['Speed Limit', 'Hour', 'Light Condition', 'Surface Condition',
         'Weather Condition', 'Person Helmet'],
        'Longitude', 'Latitude', 'Six parameters')

    helmet_t_test(crashes)

    plt.show()


if __name__ == '__main__':
    main()
