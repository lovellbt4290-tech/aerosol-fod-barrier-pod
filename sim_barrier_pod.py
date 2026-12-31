import os
import numpy as np
import matplotlib.pyplot as plt

# =====================================================================
# Rocket-Delivered Aerosol & FOD Barrier Pod — Kinematic Drift Plot
# =====================================================================
# Updated to match the passing 6-dispenser, t = 3.0s test configuration.

# --- 1. Target Parameters (Shahed-238 / Geran-3 class) ---
TARGET_SPEED_KMH = 550.0          # km/h
TARGET_SPEED_MS = TARGET_SPEED_KMH / 3.6  # ~152.8 m/s
TARGET_ALT_M = 7620.0             # ~25,000 ft
TARGET_EVASION_LAT_M = 25.0       # +/- lateral bank/weave error (m)
TARGET_EVASION_ALT_M = 20.0       # +/- climb/dive error (m)

# --- 2. Environmental Conditions (25,000 ft) ---
WIND_SPEED_MPH = 60.0             # Crosswind speed (mph)
WIND_SPEED_MS = WIND_SPEED_MPH * 0.44704  # ~26.8 m/s blowing along +X
DROP_LEAD_TIME_S = 3.0            # Shorter drift = far less wind error

# --- 3. Dispenser Parameters (Stage-2 Parafoil/Drogue Drift) ---
DESCENT_RATE_MS = 3.5             # Controlled slow descent (m/s)
PLUME_RADIUS_INIT_M = 12.0        # Initial burst cloud radius (m)
PLUME_SPREAD_RATE_MS = 2.0        # Turbulent expansion rate (m/s)

wind_drift_x = WIND_SPEED_MS * DROP_LEAD_TIME_S

# 6 dispensers staggered laterally across X (crosswind) and Z (altitude)
# Format: (label, x_offset_from_upwind, y_corridor_m, z_offset_m, dump_delay_s)
dispensers = [
    ("D1 (Far-L / High)", -35.0, -15.0,  16.0, 0.0),
    ("D2 (Mid-L / Low)",  -18.0,   0.0,  -8.0, 0.1),
    ("D3 (Ctr-L / High)",  -5.0,   0.0,  12.0, 0.2),
    ("D4 (Ctr-R / Low)",    8.0,   0.0,  -6.0, 0.2),
    ("D5 (Mid-R / High)",  20.0,  15.0,  14.0, 0.3),
    ("D6 (Far-R / Low)",   35.0,   0.0,  -8.0, 0.4),
]

# --- 4. Build the 2-Panel Plot ---
t = np.linspace(0, DROP_LEAD_TIME_S, 200)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))
fig.suptitle(
    f"Two-Stage Barrier Pod: 6-Dispenser Upwind Drift (t = {DROP_LEAD_TIME_S:.1f}s @ 25,000 ft)",
    fontsize=13, fontweight="bold"
)

colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b"]

# Panel 1: Top-Down View (X = Crosswind Drift, Y = Flight Corridor)
for (label, dx, dy, dz, delay), col in zip(dispensers, colors):
    x_start = -wind_drift_x + dx
    x_pos = x_start + WIND_SPEED_MS * t
    y_pos = np.full_like(t, dy)

    final_t = DROP_LEAD_TIME_S - delay
    r_final = PLUME_RADIUS_INIT_M + PLUME_SPREAD_RATE_MS * final_t
    circle = plt.Circle((x_pos[-1], y_pos[-1]), r_final, color=col, alpha=0.25, label=f"{label} (r={r_final:.1f}m)")
    ax1.add_patch(circle)
    ax1.plot(x_pos, y_pos, linestyle="--", color=col, alpha=0.6)
    ax1.scatter(x_start, dy, color=col, marker="x", s=60)

ax1.axvline(0, color="black", linewidth=2, linestyle="-", label="Predicted Target Track")
ax1.axvspan(-TARGET_EVASION_LAT_M, TARGET_EVASION_LAT_M, color="gray", alpha=0.15, label="±25m Lateral Evasion")
ax1.set_title("Top-Down: Upwind Release → Intercept Drift")
ax1.set_xlabel("Crosswind Axis X (m)")
ax1.set_ylabel("Along-Track Corridor Y (m)")
ax1.set_xlim(-wind_drift_x - 55, 65)
ax1.set_ylim(-50, 50)
ax1.grid(True, alpha=0.3)
ax1.legend(loc="lower left", fontsize=7.5)

# Panel 2: Head-On Cross-Section at Intercept (X vs Altitude Z)
for (label, dx, dy, dz, delay), col in zip(dispensers, colors):
    final_t = DROP_LEAD_TIME_S - delay
    x_final = -wind_drift_x + dx + WIND_SPEED_MS * DROP_LEAD_TIME_S
    z_final = TARGET_ALT_M + dz - DESCENT_RATE_MS * final_t
    r_final = PLUME_RADIUS_INIT_M + PLUME_SPREAD_RATE_MS * final_t
    circle = plt.Circle((x_final, z_final), r_final, color=col, alpha=0.32, label=label)
    ax2.add_patch(circle)
    ax2.scatter(x_final, z_final, color=col, s=25)

rect = plt.Rectangle(
    (-TARGET_EVASION_LAT_M, TARGET_ALT_M - TARGET_EVASION_ALT_M),
    2 * TARGET_EVASION_LAT_M,
    2 * TARGET_EVASION_ALT_M,
    linewidth=2, edgecolor="black", facecolor="none", linestyle="--", label="Target Evasion Box"
)
ax2.add_patch(rect)
ax2.set_title(f"Head-On View: Staggered Altitude Curtain (t = {DROP_LEAD_TIME_S:.1f}s)")
ax2.set_xlabel("Crosswind Axis X (m)")
ax2.set_ylabel("Altitude Z (m)")
ax2.set_xlim(-65, 65)
ax2.set_ylim(TARGET_ALT_M - 45, TARGET_ALT_M + 45)
ax2.grid(True, alpha=0.3)
ax2.legend(loc="lower left", fontsize=7.5)

plt.tight_layout()

# --- 5. Save PNG (with Android Downloads fallback) & Display ---
download_path = "/storage/emulated/0/Download/barrier_sim.png"
try:
    plt.savefig(download_path, dpi=150)
    print(f"SUCCESS — Saved PNG to: {download_path}")
except Exception as e:
    local_path = os.path.abspath("barrier_sim.png")
    plt.savefig(local_path, dpi=150)
    print(f"Could not write to Downloads ({e}).")
    print(f"Saved instead to: {local_path}")

print(f"Target speed: {TARGET_SPEED_MS:.1f} m/s ({TARGET_SPEED_KMH:.0f} km/h)")
print(f"Upwind release offset: {-wind_drift_x:.1f} m for {WIND_SPEED_MPH:.0f} mph crosswind")

# Display the chart directly on screen
plt.show()
