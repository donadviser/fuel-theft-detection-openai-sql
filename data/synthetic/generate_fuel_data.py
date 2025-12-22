# data/synthetic/generate_fuel_data.py
"""
Generate deterministic synthetic fuel transaction data using UK standard units
"""
import pandas as pd
import numpy as np
from datetime import timedelta


np.random.seed(42)

vehicles = [f"V{i:03}" for i in range(1, 21)]
start_date = pd.Timestamp("2024-01-01")

rows: list[dict] = []

for vehicle in vehicles:
    odometer_miles = 10_00

    # Typical UK fleet efficiency ~ 10 to 15 miles per litre
    miles_per_litre = np.random.uniform(10.0, 15.0)

    for day in range(90):
        # Not everyday has a refuel
        if np.random.rand() < 0.35:
            miles_travelled = np.random.randint(25, 180)
            odometer_miles += miles_travelled

            litres_consumed = miles_travelled / miles_per_litre
            litres_consumed += np.random.normal(0, 0.8)

            is_theft_event = np.random.rand() < 0.05
            if is_theft_event:
                litres_consumed *= np.random.uniform(1.6, 2.2)

            rows.append(
                {
                    "vehicle_id": vehicle,
                    "transaction_timestamp": start_date + timedelta(days=day),
                    "fuel_volume_litres": round(max(litres_consumed, 5), 2),
                    "odometer_miles": odometer_miles,
                    "suspected_theft_simulated": int(is_theft_event),

                }
            )

df = pd.DataFrame(rows)
df.to_csv("data/synthetic/fuel_transactions.csv", index=False)
print("Synthetic UK fuel data generated")
