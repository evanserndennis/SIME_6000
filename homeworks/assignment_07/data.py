from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

_COLUMN_RENAME = {'Decceleration': 'Deceleration'}  # Mispelled in source files


@dataclass
class SpeedData:
    speed: int
    car: np.ndarray
    driver: np.ndarray
    driver_front: np.ndarray
    passenger_front: np.ndarray
    driver_rear: np.ndarray
    passenger_rear: np.ndarray
    wind: np.ndarray
    temperature: np.ndarray
    road_angle: np.ndarray
    car_angle_1: np.ndarray
    car_angle_2: np.ndarray
    deceleration: np.ndarray
    distance: np.ndarray


class Data:
    def __init__(self, directory: Path | None = None) -> None:
        self.directory = directory or Path(__file__).resolve().parent / 'datasets'
        self.df: pd.DataFrame | None = None
        self.speeds: dict[int, SpeedData] = {}

    def load(self) -> None:
        frames = []
        for path in sorted(self.directory.glob('car_*_trials.xlsx')):
            frames.extend(self._read_workbook(path))
        self.df = pd.concat(frames, ignore_index=True)
        self.df.rename(columns=_COLUMN_RENAME, inplace=True)

    def build_speeds(self) -> None:
        for speed, trials in self.df.groupby('Speed'):
            self.speeds[int(speed)] = SpeedData(
                speed=int(speed),
                car=trials['Car'].to_numpy(),
                driver=trials['Driver'].to_numpy(),
                driver_front=trials['DriverFront'].to_numpy(),
                passenger_front=trials['PassengerFront'].to_numpy(),
                driver_rear=trials['DriverRear'].to_numpy(),
                passenger_rear=trials['PassengerRear'].to_numpy(),
                wind=trials['Wind'].to_numpy(),
                temperature=trials['Temperature'].to_numpy(),
                road_angle=trials['RoadAngle'].to_numpy(),
                car_angle_1=trials['CarAngle1'].to_numpy(),
                car_angle_2=trials['CarAngle2'].to_numpy(),
                deceleration=trials['Deceleration'].to_numpy(),
                distance=trials['Distance'].to_numpy(),
            )

    @staticmethod
    def _read_workbook(path: Path) -> list[pd.DataFrame]:
        car = int(path.stem.split('_')[1])
        frames = []
        for sheet, df in pd.read_excel(path, sheet_name=None).items():
            if not sheet.startswith('speed'):
                continue
            df['Speed'] = int(sheet[5:])
            df['Car'] = car
            frames.append(df)
        return frames
