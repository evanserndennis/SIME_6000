from pathlib import Path

import pandas as pd
from sklearn.preprocessing import MinMaxScaler

_RELEVANT_FIELDS = (
    'Crash Severity', 'Crash ID', 'Latitude', 'Longitude',
    'Speed Limit', 'Crash Time', 'Light Condition',
    'Surface Condition', 'Weather Condition', 'Person Helmet',
)

_SEVERITY_RECLASS = {
    'Possible Injury': 1, 'Non-Incapacitating Injury': 2,
    'Incapacitating Injury': 3, 'Killed': 4,
}

_LIGHT_RECLASS = {
    'Daylight': 0, 'Dawn': 1, 'Dusk': 1, 'Dark, Lighted': 2,
    'Dark, Not Lighted': 3,
}

_SURFACE_RECLASS = {'Dry': 0, 'Wet': 1}

_WEATHER_RECLASS = {'Clear': 0, 'Cloudy': 1, 'Rain': 2, 'Fog': 3}

_HELMET_RECLASS = {
    'Worn, Not Damaged': 0, 'Worn, Unk Damage': 0,
    'Worn, Damaged': 0, 'Not Worn': 1
}


class Data:
    def __init__(self, directory: Path | None = None) -> None:
        self.directory = directory or Path(__file__).resolve().parent
        # Data loads the first Excel file it finds in the directory
        self.workbook_path = next(iter(self.directory.glob('*.xlsx')))
        self.df_raw: pd.DataFrame | None = None
        self.df_clean: pd.DataFrame | None = None

    def load(self) -> None:
        self.df_raw = pd.read_excel(
            self.workbook_path, usecols=_RELEVANT_FIELDS)

    def clean(self) -> None:
        # Single events tracked multiple times, dropping
        df = self.df_raw.drop_duplicates(subset='Crash ID').copy()

        # Categorical data reclass
        df['Crash Severity'] = df['Crash Severity'].map(_SEVERITY_RECLASS)
        df['Light Condition'] = df['Light Condition'].map(_LIGHT_RECLASS)
        df['Surface Condition'] = df['Surface Condition'].map(_SURFACE_RECLASS)
        df['Weather Condition'] = df['Weather Condition'].map(_WEATHER_RECLASS)
        df['Person Helmet'] = df['Person Helmet'].map(_HELMET_RECLASS)

        df['Latitude'] = pd.to_numeric(df['Latitude'], errors='coerce')
        df['Longitude'] = pd.to_numeric(df['Longitude'], errors='coerce')
        # Items in the dataset with speed limits of -1 and 0, set to null
        df['Speed Limit'] = df['Speed Limit'].where(df['Speed Limit'] > 0)
        df['Hour'] = df['Crash Time'] // 100 + (df['Crash Time'] % 100) / 60

        self.df_clean = df.dropna(subset=['Crash Severity'])

    def get_scaled(self, columns: list[str]) -> pd.DataFrame:
        # Min-max scale columns to 0-1 (same as the lecture's hand-coded loop)
        # so no feature dominates distance; index kept to match rows back.
        x = self.df_clean[columns].dropna()
        return pd.DataFrame(
            MinMaxScaler().fit_transform(x), index=x.index, columns=x.columns)
