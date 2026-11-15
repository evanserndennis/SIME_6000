from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass
class Team:
    name: str
    years: np.ndarray
    wins: np.ndarray
    points_for: np.ndarray
    points_against: np.ndarray
    average_attendance: np.ndarray


class Data:
    def __init__(self, directory: Path | None = None) -> None:
        self.directory = directory or Path(__file__).resolve().parent
        self.df: pd.DataFrame | None = None
        self.teams: dict[str, Team] = {}

    def load(self) -> None:
        frames = []
        for path in sorted(self.directory.glob('nfl*.xlsx')):
            df = pd.read_excel(path)
            df['Year'] = int(path.stem[3:])
            frames.append(df)
        self.df = pd.concat(frames, ignore_index=True)
        self.df['Team Name'] = self.df['Team Name'].str.upper()

    def build_teams(self) -> None:
        for team_name, seasons in self.df.groupby('Team Name'):
            self.teams[team_name] = Team(
                name=team_name,
                years=seasons['Year'].to_numpy(),
                wins=seasons['Wins'].to_numpy(),
                points_for=seasons['Points For'].to_numpy(),
                points_against=seasons['Points Against'].to_numpy(),
                average_attendance=seasons['average Attendance'].to_numpy(),
            )
