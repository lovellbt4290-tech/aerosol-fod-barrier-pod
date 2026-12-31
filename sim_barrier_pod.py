import numpy as np
import matplotlib.pyplot as plt

# =====================================================================
# Rocket-Delivered Aerosol & FOD Barrier Pod — Kinematic Drift Model
# =====================================================================
# Models a 4-dispenser staggered drop upwind of a high-speed OWA jet drone
# flying at 25,000 ft (7,620 m) with upper-level crosswind.

# --- 1. Target Parameters (Shahed-238 / Geran-3 class) ---
TARGET_SPEED_KMH = 550.0          # km/h
TARGET_SPEED_MS = TARGET_SPEED_KMH / 3.6  # ~152.8 m/s
TARGET_ALT_M = 7620.0             # ~25,000 ft
TARGET_EVASION_LAT_M = 25.0       # +/- lateral bank/weave error (m)
TARGET_EVASION_ALT_M = 20.0       # +/- climb/dive error (m)

# --- 2. Environmental Conditions (25,000 ft) ---
WIND_SPEED_MPH = 60.0             # Crosswind speed (mph)
WIND_SPEED_MS = WIND_SPEED_MPH * 0.44704  # ~26.8 m/s blowing along +X
DROP_LEAD_TIME_S = 8.0            # Seconds before target arrives at Y=0

# --- 3. Dispenser Parameters (Stage-2 Parafoil/Drogue Drift) ---
DESCENT_RATE_MS = 3.5             # Controlled slow descent via drogue/parafoil (m/s)
PLUME_RADIUS_INIT_M = 6.0         # Initial cloud radius at dump (m)
PLUME_SPREAD_RATE_MS = 1.2        # Turbulent/wake expansion rate (m/s)

# Staggered upwind release offsets relative to predicted intercept (X=0, Y=0, Z=7620)
# Format: (label, x_offset_from_wind_drift, y_corridor_m, z_offset_m, dump_delay_s)
wind_drift_x = WIND_SPEED_MS * DROP_LEAD_TIME_S

dispensers = [
    ("D1 (High Tier)",   0.0,  -20.0,  28.0, 0.0),
    ("D2 (Mid-Left)",    0.0,    0.0,   5.0, 0.5),
    ("D3 (Mid-Right)",   0.0,   20.0,   5.0, 0.5),
    ("D4 (Low Tier)",    0.0,    0.0, -18.0, 1.0),
]

# --- 4. Simulation Loop ---
t = np.linspace(0, DROP_LEAD_TIME_S, 200)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))
fig.suptitle("Two-Stage Barrier Pod: Upwind Drift & Tiered Coverage at 25,000 ft", fontsize=13, fontweight="bold")

colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]

# Panel 1: Top-Down View (X = Crosswind Drift, Y = Flight Corridor)
for (label, dx, dy, dz, delay), col in zip(dispensers, colors):
    active_t = np.maximum(t - delay, 0.0)
    # Initial release point is placed upwind (-wind_drift_x)
    x_start = -wind_drift_x + dx
    x_pos = x_start + WIND_SPEED_MS * t
    y_pos = np.full_like(t, dy)

    # Final cloud circle at intercept time (t = DROP_LEAD_TIME_S)
    final_t = DROP_LEAD_TIME_S - delay
    r_final = PLUME_RADIUS_INIT_M + PLUME_SPREAD_RATE_MS * final_t
    circle = plt.Circle((x_pos[-1], y_pos[-1]), r_final, color=col, alpha=0.25, label=f"{label} (r={r_final:.1f}m)")
    ax1.add_patch(circle)
    ax1.plot(x_pos, y_pos, linestyle="--", color=col, alpha=0.6)
    ax1.scatter(x_start, dy, color=col, marker="x", s=60)

# Draw target path and evasion envelope
ax1.axvline(0, color="black", linewidth=2, linestyle="-", label="Predicted Target Track")
ax1.axvspan(-TARGET_EVASION_LAT_M, TARGET_EVASION_LAT_M, color="gray", alpha=0.15, label="±25m Lateral Evasion")
ax1.set_title("Top-Down: Upwind Release → Intercept Drift")
ax1.set_xlabel("Crosswind Axis X (m)")
ax1.set_ylabel("Along-Track Corridor Y (m)")
ax1.set_xlim(-wind_drift_x - 30, 60)
ax1.set_ylim(-55, 55)
ax1.grid(True, alpha=0.3)
ax1.legend(loc="lower left", fontsize=8)

# Panel 2: Head-On Cross-Section at Intercept (X vs Altitude Z)
for (label, dx, dy, dz, delay), col in zip(dispensers, colors):
    final_t = DROP_LEAD_TIME_S - delay
    x_final = -wind_drift_x + dx + WIND_SPEED_MS * DROP_LEAD_TIME_S
    z_final = TARGET_ALT_M + dz - DESCENT_RATE_MS * final_t
    r_final = PLUME_RADIUS_INIT_M + PLUME_SPREAD_RATE_MS * final_t
    circle = plt.Circle((x_final, z_final), r_final, color=col, alpha=0.35, label=label)
    ax2.add_patch(circle)
    ax2.scatter(x_final, z_final, color=col, s=25)

# Draw target evasion box in cross-section
rect = plt.Rectangle(
    (-TARGET_EVASION_LAT_M, TARGET_ALT_M - TARGET_EVASION_ALT_M),
    2 * TARGET_EVASION_LAT_M,
    2 * TARGET_EVASION_ALT_M,
    linewidth=2, edgecolor="black", facecolor="none", linestyle="--", label="Target Evasion Box"
)
ax2.add_patch(rect)
ax2.set_title("Head-On View: Staggered Altitude Curtain (t = 8.0s)")
ax2.set_xlabel("Crosswind Axis X (m)")
ax2.set_ylabel("Altitude Z (m)")
ax2.set_xlim(-55, 55)
ax2.set_ylim(TARGET_ALT_M - 55, TARGET_ALT_M + 55)
ax2.grid(True, alpha=0.3)
ax2.legend(loc="lower left", fontsize=8)

plt.tight_layout()
plt.savefig("barrier_sim.png", dpi=150)
print(f"Target speed: {TARGET_SPEED_MS:.1f} m/s ({TARGET_SPEED_KMH:.0f} km/h)")
print(f"Upwind release offset required: {-wind_drift_x:.1f} m for {WIND_SPEED_MPH:.0f} mph crosswind")
print(f"Saved visualization to barrier_sim.png")
