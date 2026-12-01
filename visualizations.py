
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_DIR / "outputs" / "flights_cleaned.csv"
OUTPUT_DIR = PROJECT_DIR / "outputs" / "visualizations"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load cleaned data
flights = pd.read_csv(DATA_PATH)

 #Visualization 1 : Count flights by month

monthly_flights = flights.groupby("MONTH").size()
month_names = {
    1: "January",
    2: "February",
    3: "March"
}
monthly_flights.index = monthly_flights.index.map(month_names)

# Create chart
plt.figure(figsize=(9, 5))
bars = plt.bar(
    monthly_flights.index,
    monthly_flights.values,
    edgecolor="black"
)

plt.title("Monthly Flight Volume — U.S. Airlines (2015)")
plt.xlabel("Month")
plt.ylabel("Number of Flight Records")
plt.grid(axis="y", linestyle="--", alpha=0.4)

# Display values on the bars
plt.bar_label(bars, fmt="%.0f", padding=3)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / "01_monthly_flight_volume.png", dpi=300)
plt.show()

print("Chart saved to:", OUTPUT_DIR / "01_monthly_flight_volume.png")


# Visualization 2: Average arrival delay by day of week

day_delay = (
    flights.groupby("DAY_OF_WEEK")["ARRIVAL_DELAY"]
    .mean()
    .reindex([1, 2, 3, 4, 5, 6, 7])
)

day_names = ["Monday", "Tuesday", "Wednesday", "Thursday",
             "Friday", "Saturday", "Sunday"]

plt.figure(figsize=(10, 5))
bars = plt.bar(day_names, day_delay.values, edgecolor="black")

plt.title("Average Arrival Delay by Day of the Week")
plt.xlabel("Day of the Week")
plt.ylabel("Average Arrival Delay (Minutes)")
plt.xticks(rotation=25, ha="right")
plt.axhline(0, color="black", linewidth=0.8)
plt.grid(axis="y", linestyle="--", alpha=0.4)
plt.bar_label(bars, fmt="%.2f", padding=3)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / "02_arrival_delay_by_day.png", dpi=300)
plt.show()

print("Chart saved to:", OUTPUT_DIR / "02_arrival_delay_by_day.png")


# Visualization 3: Flight cancellation reasons

cancelled = flights[flights["CANCELLED"] == 1]

reason_counts = cancelled["CANCELLATION_REASON"].map({
    "A": "Airline/Carrier",
    "B": "Weather",
    "C": "Air System (NAS)",
    "D": "Security"
}).value_counts()

plt.figure(figsize=(8, 5))
bars = plt.bar(
    reason_counts.index,
    reason_counts.values,
    edgecolor="black"
)

plt.title("Flight Cancellations by Recorded Reason")
plt.xlabel("Cancellation Reason")
plt.ylabel("Number of Cancelled Flights")
plt.grid(axis="y", linestyle="--", alpha=0.4)
plt.bar_label(bars, fmt="%.0f", padding=3)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / "03_cancellation_reasons.png", dpi=300)
plt.show()

print("Chart saved to:", OUTPUT_DIR / "03_cancellation_reasons.png")

Visualization 4: Average arrival delay by airline

airline_delays = (
    flights.groupby("AIRLINE")["ARRIVAL_DELAY"]
    .mean()
    .dropna()
    .sort_values(ascending=False)
)

plt.figure(figsize=(10, 6))
bars = plt.bar(
    airline_delays.index,
    airline_delays.values,
    edgecolor="black"
)

plt.title("Average Arrival Delay by Airline")
plt.xlabel("Airline Code")
plt.ylabel("Average Arrival Delay (Minutes)")
plt.xticks(rotation=45)
plt.grid(axis="y", linestyle="--", alpha=0.4)
plt.bar_label(bars, fmt="%.1f", padding=3)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / "04_average_delay_by_airline.png", dpi=300)
plt.show()

print("Chart saved to:", OUTPUT_DIR / "04_average_delay_by_airline.png")


# Visualization 5: Monthly flight volume vs. average arrival delay

monthly_stats = flights.groupby("MONTH").agg(
    flight_count=("MONTH", "size"),
    avg_arrival_delay=("ARRIVAL_DELAY", "mean")
).reset_index()

fig, ax1 = plt.subplots(figsize=(10, 6))

ax1.bar(
    monthly_stats["MONTH"],
    monthly_stats["flight_count"],
    edgecolor="black",
    alpha=0.7
)
ax1.set_xlabel("Month")
ax1.set_ylabel("Number of Flights")
ax1.set_xticks(monthly_stats["MONTH"])
ax1.grid(axis="y", linestyle="--", alpha=0.3)

ax2 = ax1.twinx()
ax2.plot(
    monthly_stats["MONTH"],
    monthly_stats["avg_arrival_delay"],
    marker="o",
    linewidth=2
)
ax2.set_ylabel("Average Arrival Delay (Minutes)")

plt.title("Monthly Flight Volume and Average Arrival Delay")
fig.tight_layout()
plt.savefig(
    OUTPUT_DIR / "05_monthly_volume_vs_delay.png",
    dpi=300
)
plt.show()

print("Chart saved to:", OUTPUT_DIR / "05_monthly_volume_vs_delay.png")
