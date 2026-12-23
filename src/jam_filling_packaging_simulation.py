"""
Synthetic simulation of the filling and packaging stages of a jam production line.

IMPORTANT:
- This is an educational prototype, not a validated industrial Digital Twin.
- All numerical settings are illustrative assumptions, not real factory measurements.
- Use technical sources to justify the choice of variables and explain assumptions.
- Change the assumptions only when you can explain and reference your reasoning.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

rng = np.random.default_rng(42)

# Illustrative model assumptions (document and justify these in your report).
N_BATCHES = 5
JARS_PER_BATCH = 200
TARGET_FILL_G = 250.0
FILL_LOWER_G = 245.0
FILL_UPPER_G = 255.0

rows = []
current_time = datetime(2026, 12, 23, 8, 0, 0)
jar_number = 0

for batch_num in range(1, N_BATCHES + 1):
    batch_id = f"JAM-B{batch_num:03d}"
    fill_disruption = batch_num in (3, 5)
    pack_disruption = batch_num in (4, 5)

    for local_jar in range(1, JARS_PER_BATCH + 1):
        jar_number += 1

        # FILLING
        fill_fault = "None"
        fill_downtime_s = 0.0
        fill_status = "Running"

        if fill_disruption and 65 <= local_jar <= 80:
            fill_status = "Stopped"
            fill_fault = "Filling nozzle interruption"
            fill_downtime_s = float(rng.uniform(8, 20))
        elif rng.random() < 0.012:
            fill_status = "Stopped"
            fill_fault = "Brief filling interruption"
            fill_downtime_s = float(rng.uniform(3, 10))

        fill_cycle_s = max(1.2, rng.normal(2.4, 0.18))
        if fill_disruption:
            fill_cycle_s += 0.15

        fill_sd = 2.2 if not fill_disruption else 3.8
        actual_fill_g = float(rng.normal(TARGET_FILL_G, fill_sd))
        if fill_disruption and 65 <= local_jar <= 80:
            actual_fill_g = float(rng.normal(242.5, 2.0))

        fill_pass = FILL_LOWER_G <= actual_fill_g <= FILL_UPPER_G
        fill_rejected = not fill_pass

        # PACKAGING: only filling-approved jars are passed forward.
        packaging_attempted = bool(fill_pass)
        pack_status = "Not processed"
        pack_fault = "Not applicable"
        pack_downtime_s = 0.0
        pack_cycle_s = np.nan
        packaging_defect = False
        packaged = False

        if packaging_attempted:
            pack_status = "Running"
            pack_fault = "None"

            if pack_disruption and 110 <= local_jar <= 125:
                pack_status = "Stopped"
                pack_fault = "Packaging conveyor interruption"
                pack_downtime_s = float(rng.uniform(7, 18))
            elif rng.random() < 0.015:
                pack_status = "Stopped"
                pack_fault = "Brief packaging interruption"
                pack_downtime_s = float(rng.uniform(3, 12))

            pack_cycle_s = max(1.8, rng.normal(3.2, 0.25))
            if pack_disruption:
                pack_cycle_s += 0.2

            defect_probability = 0.025 if not pack_disruption else 0.055
            packaging_defect = bool(rng.random() < defect_probability)
            if packaging_defect:
                pack_fault = "Packaging quality defect"
            else:
                packaged = True

        current_time += timedelta(seconds=fill_cycle_s + fill_downtime_s)
        rows.append({
            "timestamp": current_time.isoformat(sep=" ", timespec="seconds"),
            "batch_id": batch_id,
            "jar_id": f"JAR-{jar_number:04d}",
            "filling_machine_status": fill_status,
            "target_fill_g": TARGET_FILL_G,
            "actual_fill_g": round(actual_fill_g, 2),
            "filling_cycle_time_s": round(fill_cycle_s, 2),
            "filling_downtime_s": round(fill_downtime_s, 2),
            "filling_fault": fill_fault,
            "filling_quality_pass": fill_pass,
            "filling_rejected": fill_rejected,
            "packaging_attempted": packaging_attempted,
            "packaging_machine_status": pack_status,
            "packaging_cycle_time_s": round(float(pack_cycle_s), 2) if packaging_attempted else np.nan,
            "packaging_downtime_s": round(pack_downtime_s, 2),
            "packaging_fault": pack_fault,
            "packaging_defect": packaging_defect,
            "packaged_successfully": packaged
        })

        if packaging_attempted and not np.isnan(pack_cycle_s):
            current_time += timedelta(seconds=float(pack_cycle_s) + pack_downtime_s)

data = pd.DataFrame(rows)
data.to_csv("jam_filling_packaging_synthetic_data.csv", index=False)

# Batch-level KPI summary
summary_rows = []
for batch_id, group in data.groupby("batch_id"):
    fill_attempted = len(group)
    fill_rejected = int(group["filling_rejected"].sum())
    pack_attempted = int(group["packaging_attempted"].sum())
    pack_defects = int(group["packaging_defect"].sum())
    fill_run = float(group["filling_cycle_time_s"].sum())
    fill_down = float(group["filling_downtime_s"].sum())
    pack_run = float(group["packaging_cycle_time_s"].fillna(0).sum())
    pack_down = float(group["packaging_downtime_s"].sum())

    summary_rows.append({
        "batch_id": batch_id,
        "jars_filling_attempted": fill_attempted,
        "jars_filling_accepted": fill_attempted - fill_rejected,
        "jars_filling_rejected": fill_rejected,
        "filling_rejection_rate_pct": round(100 * fill_rejected / fill_attempted, 2),
        "jars_sent_to_packaging": pack_attempted,
        "jars_packaged_successfully": int(group["packaged_successfully"].sum()),
        "packaging_defects": pack_defects,
        "packaging_defect_rate_pct": round(100 * pack_defects / pack_attempted, 2) if pack_attempted else 0,
        "average_fill_quantity_g": round(group["actual_fill_g"].mean(), 2),
        "average_filling_cycle_time_s": round(group["filling_cycle_time_s"].mean(), 2),
        "average_packaging_cycle_time_s": round(group["packaging_cycle_time_s"].mean(), 2),
        "filling_downtime_s": round(fill_down, 2),
        "packaging_downtime_s": round(pack_down, 2),
        "filling_availability_pct": round(100 * fill_run / (fill_run + fill_down), 2) if fill_run + fill_down else 100,
        "packaging_availability_pct": round(100 * pack_run / (pack_run + pack_down), 2) if pack_run + pack_down else 100,
    })

pd.DataFrame(summary_rows).to_csv("jam_production_batch_summary.csv", index=False)
print("Created synthetic data and batch summary CSV files.")
