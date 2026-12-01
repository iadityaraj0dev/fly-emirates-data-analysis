import pandas as pd
from pathlib import Path

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load datasets
flights = pd.read_csv(DATA_DIR / "flights.csv")
airlines = pd.read_csv(DATA_DIR / "airlines.csv")
airports = pd.read_csv(DATA_DIR / "airports.csv")

# 1. Remove exact duplicate rows
flights = flights.drop_duplicates()
airlines = airlines.drop_duplicates()
airports = airports.drop_duplicates()

# 2. Correct data types
flights["YEAR"] = pd.to_numeric(flights["YEAR"], errors="coerce").astype("Int64")
flights["MONTH"] = pd.to_numeric(flights["MONTH"], errors="coerce").astype("Int64")
flights["DAY"] = pd.to_numeric(flights["DAY"], errors="coerce").astype("Int64")
flights["DAY_OF_WEEK"] = pd.to_numeric(
    flights["DAY_OF_WEEK"], errors="coerce"
).astype("Int64")

# 3. Standardize text columns
for df in [flights, airlines, airports]:
    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].str.strip()

# 4. Convert airport coordinates to numeric
airports["LATITUDE"] = pd.to_numeric(
    airports["LATITUDE"], errors="coerce"
)
airports["LONGITUDE"] = pd.to_numeric(
    airports["LONGITUDE"], errors="coerce"
)

# 5. Save cleaned datasets separately
flights.to_csv(OUTPUT_DIR / "flights_cleaned.csv", index=False)
airlines.to_csv(OUTPUT_DIR / "airlines_cleaned.csv", index=False)
airports.to_csv(OUTPUT_DIR / "airports_cleaned.csv", index=False)

print("Data cleaning completed.")
print("Original CSV files were not modified.")
print("Cleaned datasets saved in the outputs folder.")

print("\nFinal dataset sizes:")
print("Flights:", flights.shape)
print("Airlines:", airlines.shape)
print("Airports:", airports.shape)
