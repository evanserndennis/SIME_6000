import matplotlib.pyplot as plt
import numpy as np
from data import Data
from regression import eliminate, fit
from scipy import stats


def plot_residuals(model, x, y, title):
    # One panel per surviving predictor, plus one against the output
    terms = [name for name in model.params.index if name != 'const']
    fig, axes = plt.subplots(
        1, len(terms) + 1, figsize=(4 * (len(terms) + 1), 4), squeeze=False)
    for ax, name in zip(axes[0], terms):
        ax.scatter(x[name], model.resid, s=4)
        ax.set_xlabel(name)
    axes[0][-1].scatter(y, model.resid, s=4)
    axes[0][-1].set_xlabel(y.name)
    for ax in axes[0]:
        ax.axhline(0, color='gray', linestyle='--')
        ax.set_ylabel('Residual')
    fig.suptitle(title)
    fig.tight_layout()


def main() -> None:
    data = Data()
    data.load()
    data.build_speeds()

    # Problem 01: Driver front force between 40 and 50 mph
    print('Problem 01: Driver Front Force, 40 to 50 mph')

    band = [data.speeds[speed] for speed in range(40, 51)]
    forces = np.concatenate([s.driver_front for s in band])
    peak = max(band, key=lambda s: s.driver_front.max())
    peak_car = peak.car[peak.driver_front.argmax()]

    low, high = stats.t.interval(
        0.999, df=len(forces) - 1, loc=forces.mean(), scale=stats.sem(forces))

    print(f'    Max force: {forces.max():.2f} '
          f'(car {peak_car}, {peak.speed} mph)')
    print(f'    99.9% CI for mean force: ({low:.2f}, {high:.2f})\n')

    # Problem 02: Driver front force vs. speed, 25 mph and up
    print('Problem 02: Driver Front Force vs. Speed (25+ mph)')

    fast = data.df[data.df['Speed'] >= 25]
    model = fit(fast[['Speed']], fast['DriverFront'])
    predicted = model.predict([[1, 45]])[0]

    print(f'    Model: E(Force) = {model.params["Speed"]:.2f} * Speed + '
          f'{model.params["const"]:.2f}')
    print(f'    R-squared: {model.rsquared:.4f}')
    print(f'    Slope p-value: {model.pvalues["Speed"]:.4f}')
    print(f'    Predicted force at 45 mph: {predicted:.2f}\n')

    plt.figure()
    plt.scatter(fast['Speed'], fast['DriverFront'], s=4)
    line_x = np.array([25, 50])
    plt.plot(line_x, model.params['const'] + model.params['Speed'] * line_x,
             color='red')
    plt.title('Driver Front Force vs. Speed (25+ mph)')
    plt.xlabel('Speed (mph)')
    plt.ylabel('Force')

    plot_residuals(model, fast[['Speed']], fast['DriverFront'],
                   'Driver front, residuals')

    # Problem 02: The model is a reasonable fit, r-squared is 0.79, low p-values
    # across the board, and residuals show no patterns. Predicted force at
    # 45 mph: 1364.88

    # Problem 03: Passenger (right) front force, multiple regression
    print('Problem 03: Passenger Front Force, Multiple Regression')

    x = data.df[['Speed', 'Temperature', 'Wind', 'RoadAngle', 'CarAngle1',
                 'CarAngle2', 'Distance', 'Deceleration']]
    y = data.df['PassengerFront']
    model = eliminate(x, y)

    print(model.summary())

    plot_residuals(model, x, y, 'Passenger front, residuals')
    plt.show()

    # Problem 03: Elimination removed distance, temperature, and road angle.
    # Remaining model (speed, wind, car angle 01, car angle 02, and deceleration)
    # has an r-squared of 0.99, and extremely low p-values across the board
    # (F-statistic and model parameters). Residual plots show no patterns, this
    # model is good.


if __name__ == '__main__':
    main()
