"""
Jam line digital twin prototype (filling and packaging).
Replays the synthetic jar data, raises alarms and tests fill adjustments.
Built to work with Neffie's simulation repository (MIT licence).

Install: pip install pandas numpy matplotlib scikit-learn
Run:     python jam_digital_twin.py [data.csv]
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button, Slider
from sklearn.ensemble import IsolationForest

LOW, HIGH = 245.0, 255.0
WINDOW = 20

names = sys.argv[1:] or [r"..\data\jam_filling_packaging_synthetic_data.csv",
                         r"..\data\jam_filling_packaging_data.csv"]
path = next((p for p in names if Path(p).exists()), None)
if path is None:
    sys.exit("CSV not found. Put it in this folder or pass its path.")
df = pd.read_csv(path)

# Rolling measures: what the twin "sees" over the last 20 jars of each batch
def rolling(column, how):
    r = df.groupby("batch_id")[column].rolling(WINDOW, min_periods=WINDOW)
    return getattr(r, how)().reset_index(level=0, drop=True).sort_index()

features = pd.DataFrame({
    "fill_mean": rolling("actual_fill_g", "mean"),
    "fill_std": rolling("actual_fill_g", "std"),
    "fill_down": rolling("filling_downtime_s", "sum"),
    "pack_down": rolling("packaging_downtime_s", "sum"),
}).dropna()

# AI: learn normal behaviour from batches 1 and 2, then flag unusual windows
normal = features[df.loc[features.index, "batch_id"].isin(["JAM-B001", "JAM-B002"])]
model = IsolationForest(contamination=0.02, random_state=42).fit(normal)
df["anomaly"] = False
df.loc[features.index, "anomaly"] = model.predict(features) == -1

print("Jars flagged by the anomaly model, per batch:")
print(df.groupby("batch_id")["anomaly"].sum().to_string())

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
fig.subplots_adjust(bottom=0.2, top=0.82, hspace=0.25)
status = fig.text(0.07, 0.97, "", va="top", family="monospace")
slider = Slider(fig.add_axes([0.2, 0.07, 0.5, 0.03]),
                "Fill adjustment (g)", -5, 8, valinit=0, valstep=0.5)
button = Button(fig.add_axes([0.8, 0.055, 0.12, 0.06]), "Pause")
state = {"n": 1, "running": True}


def draw():
    n, offset = state["n"], slider.val
    seen = df.iloc[:n]
    fill = seen["actual_fill_g"] + offset
    rejected = ~fill.between(LOW, HIGH)
    now = seen.iloc[-1]
    recent = seen[seen.batch_id == now.batch_id].tail(WINDOW)
    recent_fill = recent.actual_fill_g + offset

    alarms = []
    if (~recent_fill.between(LOW, HIGH)).mean() > 0.15:
        side = "under" if recent_fill.mean() < 250 else "over/variable"
        alarms.append(f"Fill rejects high ({side}): check nozzle")
    if recent.filling_downtime_s.sum() > 20:
        alarms.append("Filling stoppages: inspect filler")
    if recent.packaging_downtime_s.sum() > 20:
        alarms.append("Packaging stoppages: inspect conveyor")
    if now.anomaly:
        alarms.append("AI: unusual pattern, operator to review")

    status.set_text(
        f"{now.batch_id}  {now.jar_id}   Filler: {now.filling_machine_status}"
        f"   Packer: {now.packaging_machine_status}\n"
        f"Reject rate: {rejected.mean():.1%} (recorded "
        f"{seen.filling_rejected.mean():.1%})   Downtime: filling "
        f"{seen.filling_downtime_s.sum():.0f} s, packaging "
        f"{seen.packaging_downtime_s.sum():.0f} s\n"
        "ALARMS: " + ("; ".join(alarms[:2]) or "none") +
        ("\n        " + "; ".join(alarms[2:]) if alarms[2:] else ""))

    ax1.clear()
    ax1.scatter(range(n), fill, s=6,
                c=rejected.map({True: "red", False: "green"}))
    ax1.axhline(LOW, ls="--", c="grey")
    ax1.axhline(HIGH, ls="--", c="grey")
    ax1.set(ylabel="Fill (g)", xlim=(0, len(df)), ylim=(232, 268))

    ax2.clear()
    ax2.plot(seen.filling_downtime_s.values, label="Filling")
    ax2.plot(seen.packaging_downtime_s.values, label="Packaging")
    flags = seen.index[seen.anomaly]
    ax2.scatter(flags, [22] * len(flags), marker="|", c="purple",
                label="AI flag")
    ax2.set(xlabel="Jar", ylabel="Downtime (s)", ylim=(0, 25))
    ax2.legend(loc="upper left")


def step(_):
    if state["running"] and state["n"] < len(df):
        state["n"] = min(state["n"] + 5, len(df))
        draw()


def toggle(_):
    state["running"] = not state["running"]
    button.label.set_text("Pause" if state["running"] else "Play")
    fig.canvas.draw_idle()


button.on_clicked(toggle)
slider.on_changed(lambda _: (draw(), fig.canvas.draw_idle()))
draw()
animation = FuncAnimation(fig, step, interval=100, cache_frame_data=False)
plt.show()
