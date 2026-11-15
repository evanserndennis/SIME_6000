import matplotlib.pyplot as plt
from data import Data
from regression import Fit, fit_all


def select_team(fits: dict[str, Fit], field: str,
                find_max: bool = False) -> tuple[str, Fit]:
    pick = max if find_max else min
    return pick(fits.items(), key=lambda item: getattr(item[1], field))


def main() -> None:
    data = Data()
    data.load()
    data.build_teams()

    # Problem 01: Attendance vs. Wins
    print('Problem 01: Attendance vs. Wins')

    problem_01 = fit_all(data.teams, 'wins', 'average_attendance')
    lowest_m_01, fit_low_01 = select_team(problem_01, 'slope')
    highest_p_01, fit_high_01 = select_team(problem_01, 'slope_p_value', find_max=True)
    
    print(f'    Lowest m: {lowest_m_01.title()}, m={fit_low_01.slope:.2f}')
    print(f'    Highest p: {highest_p_01.title()}, p={fit_high_01.slope_p_value:.4f}\n')

    '''
    Answer 01: Attendance vs. Wins
        Lowest m: Packers, m=-439.22
        Highest p: Raiders, p=0.9938
    '''

    # Problem 02: Points vs. Attendance
    print('Problem 02: Points vs. Attendance')

    problem_02 = fit_all(data.teams, 'points_for', 'average_attendance')
    lowest_m_02, fit_low_02 = select_team(problem_02, 'slope')
    highest_m_02, fit_high_02 = select_team(problem_02, 'slope', find_max=True)

    print(f'    Lowest m: {lowest_m_02.title()}, m={fit_low_02.slope:.2f}')
    print(f'    Highest m: {highest_m_02.title()}, m={fit_high_02.slope:.2f}\n')

    '''
    Answer 02: Points vs. Attendance
        Lowest m: Buccaneers, m=-42.94
        Highest m: Lions, m=49.17
    '''

    # Problem 03: Points Against vs. Wins
    print('\nProblem 03: Points Against vs. Wins')

    problem_03 = fit_all(data.teams, 'points_against', 'wins')
    lowest_m_03, fit_low_03 = select_team(problem_03, 'slope')
    highest_m_03, fit_high_03 = select_team(problem_03, 'slope', find_max=True)

    print(f'    Lowest m: {lowest_m_03.title()}, m={fit_low_03.slope:.2f}')
    print(f'    Highest m: {highest_m_03.title()}, m={fit_high_03.slope:.2f}\n')

    '''
    Answer 03: Points Against vs. Wins
        Lowest m: Rams, m=-0.06
        Highest m: Eagles, m=-0.02
    '''

    # Model fit commentary
    chiefs = problem_01['CHIEFS']
    seasons = data.teams['CHIEFS'].years

    print('Model fit commentary')
    print(f'Model: E(Attendance) = {chiefs.slope:.2f} * Wins + {chiefs.intercept:.2f}')
    print(f'R-squared: {chiefs.r_squared:.4f}')
    print(f'F-statistic p-value: {chiefs.f_p_value:.4f}\n')

    print(f'Intercept p-value: {chiefs.intercept_p_value:.4f}')
    print(f'Slope p-value: {chiefs.slope_p_value:.4f}')

    plt.scatter(seasons, chiefs.residuals)
    plt.axhline(0, color='gray', linestyle='--')
    plt.title('Chiefs: Residuals of P1 (Attendance vs. Wins)')
    plt.xlabel('Season')
    plt.ylabel('Residual (Attendance)')
    plt.show()

    '''
    For the Chiefs on problem 01, the R-squared is incredibly weak.
    Coupled with a high overall model p-value, high slope p-value,
    and a residual plot with a clear pattern (reminds me of an X),
    this linear model is a poor fit.  I would recommend experimenting
    with some non-linear models.

    Model: E(Attendance) = 211.96 * Wins + 70974.21
    R-squared: 0.0813
    F-statistic p-value: 0.3029

    Intercept p-value: 0.0000 (Not zero, but very small)
    Slope p-value: 0.3029

    Run file to see residuals graph
    '''


if __name__ == '__main__':
    main()
