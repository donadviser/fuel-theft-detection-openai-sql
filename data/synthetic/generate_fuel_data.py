# data/synthetic/generate_fuel_data.py
"""
Generate deterministic synthetic fuel transaction data using UK standard units.
Designed to exercise multi-rule theft scoring.
"""

import pandas as pd
import numpy as np
from datetime import timedelta

np.random.seed(42)

vehicles = [f"V{i:03}" for i in range(1, 21)]
start_date = pd.Timestamp("2024-01-01")

rows: list[dict] = []

for vehicle in vehicles:
    odometer_miles = 10_000

    # Typical UK fleet efficiency
    miles_per_litre = np.random.uniform(10.0, 15.0)

    for day in range(90):

        # -------------------------------
        # Base realistic behaviour
        # -------------------------------
        fuel_volume_litres = np.random.uniform(35, 55)
        miles_travelled = np.random.uniform(80, 250)

        # -------------------------------
        # Inject short-distance refuel (≈5%)
        # -------------------------------
        if np.random.random() < 0.05:
            miles_travelled = np.random.uniform(1, 10)
            fuel_volume_litres = np.random.uniform(25, 45)

        # -------------------------------
        # Inject overfill anomaly (≈2%)
        # -------------------------------
        if np.random.random() < 0.02:
            fuel_volume_litres = np.random.uniform(85, 120)

        # -------------------------------
        # Inject behavioural spike (≈3%)
        # Can overlap with other anomalies
        # -------------------------------
        if np.random.random() < 0.03:
            fuel_volume_litres *= np.random.uniform(1.8, 2.2)

        # -------------------------------
        # Update odometer
        # -------------------------------
        odometer_miles += miles_travelled

        # -------------------------------
        # Latent theft label (not used by rules)
        # -------------------------------
        suspected_theft_simulated = int(np.random.random() < 0.08)

        rows.append(
            {
                "vehicle_id": vehicle,
                "transaction_timestamp": start_date + timedelta(days=day),
                "fuel_volume_litres": round(fuel_volume_litres, 1),
                "odometer_miles": round(odometer_miles, 1),
                "suspected_theft_simulated": suspected_theft_simulated,
            }
        )

df = pd.DataFrame(rows)
df.to_csv("data/synthetic/fuel_transactions.csv", index=False)
print("Synthetic UK fuel data generated (multi-rule capable)")
