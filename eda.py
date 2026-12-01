
import pandas as pd
from pathlib import Path

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_DIR / "outputs"

# Load cleaned flight data
flights = pd.read_csv(OUTPUT_DIR / "flights_cleaned.csv")

print("=" * 50)
print("FLY EMIRATES PROJECT - EXPLORATORY DATA ANALYSIS")
print("=" * 50)

# 1. Dataset overview
print("\n1. DATASET OVERVIEW")
print("Total flight records:", len(flights))
print("Total columns:", len(flights.columns))
print("Date range:", flights["MONTH"].min(), "to", flights["MONTH"].max(),
      "(month numbers)")

# 2. Summary statistics
print("\n2. SUMMARY STATISTICS")
columns = [
    "DEPARTURE_DELAY",
    "ARRIVAL_DELAY",
    "DISTANCE",
    "SCHEDULED_TIME"
]
print(flights[columns].describe().round(2))

# 3. Flight volume by month
print("\n3. FLIGHT VOLUME BY MONTH")
monthly = flights.groupby("MONTH").size()
print(monthly.to_string())

# 4. Average arrival delay by day of week
print("\n4. AVERAGE ARRIVAL DELAY BY DAY")
daily_delay = (
    flights.groupby("DAY_OF_WEEK")["ARRIVAL_DELAY"]
    .mean()
    .round(2)
)
print(daily_delay.to_string())

# 5. Cancellation analysis
print("\n5. CANCELLATION ANALYSIS")
cancelled = flights[flights["CANCELLED"] == 1]

print("Cancelled flights:", len(cancelled))
print(
    "Cancellation rate (%):",
    round(flights["CANCELLED"].mean() * 100, 2)
)

print("\nCancellation reasons:")
print(cancelled["CANCELLATION_REASON"].value_counts(dropna=False))

# 6. Delay type summary
print("\n6. DELAY TYPE SUMMARY")
delay_columns = [
    "AIRLINE_DELAY",
    "WEATHER_DELAY",
    "AIR_SYSTEM_DELAY",
    "SECURITY_DELAY",
    "LATE_AIRCRAFT_DELAY"
]

print(flights[delay_columns].sum().round(0).to_string())

print("\nEDA completed.")
