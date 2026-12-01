import pandas as pd
from pathlib import Path

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"

# Load datasets
flights = pd.read_csv(DATA_DIR / "flights.csv")
airlines = pd.read_csv(DATA_DIR / "airlines.csv")
airports = pd.read_csv(DATA_DIR / "airports.csv")

# Inspect datasets
datasets = {
    "Flights": flights,
    "Airlines": airlines,
    "Airports": airports,
}

for name, df in datasets.items():
    print(f"\n{'=' * 45}")
    print(f"{name.upper()} DATASET")
    print(f"{'=' * 45}")

    print("Rows and columns:", df.shape)
    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isna().sum())

    print("\nDuplicate rows:", df.duplicated().sum())

    print("\nFirst 5 rows:")
    print(df.head())
