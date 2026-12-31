import numpy as np

# =====================================================================
# Rocket-Delivered Barrier Pod — Monte Carlo & Density Test Harness
# =====================================================================
rng = np.random.default_rng(42)
N_TRIALS = 1000

# --- Target & Environment ---
TARGET_ALT_M = 7620.0             # ~25,000 ft
NOMINAL_WIND_MPH = 60.0           # Nominal crosswind (mph)
WIND_GUST_STD_MPH = 15.0          # Random gust uncertainty (mph)
DROP_LEAD_TIME_S = 3.0            # Shorter drift = far less wind error
TIMING_JITTER_STD_S = 0.75        # Release / radar-cue timing error (s)

TARGET_EVASION_LAT_M = 25.0       # +/- max lateral maneuver (m)
TARGET_EVASION_ALT_M = 20.0       # +/- max vertical maneuver (m)

# --- Dispenser & Payload Parameters ---
PAYLOAD_MASS_KG = 3.0             # Fine abrasive/inert dust per dispenser
DESCENT_RATE_MS = 3.5             # Controlled parafoil/drogue descent (m/s)
PLUME_RADIUS_INIT_M = 12.0        # Larger burst cloud at deployment
PLUME_SPREAD_RATE_MS = 2.0        # Faster turbulent spread

# Real-world reference threshold: severe turbine flameout encounters (~70-320 mg/m^3)
LETHAL_DENSITY_THRESHOLD_MG_M3 = 100.0

nominal_wind_ms = NOMINAL_WIND_MPH * 0.44704
wind_drift_x = nominal_wind_ms * DROP_LEAD_TIME_S

# 6 dispensers staggered laterally across X (crosswind) and Z (altitude)
# Format: (x_offset_from_upwind, y_offset_m, z_offset_m, dump_delay_s)
dispensers = [
    (-35.0, -15.0,  16.0, 0.0),   # D1 Far-Left / High
    (-18.0,   0.0,  -8.0, 0.1),   # D2 Mid-Left / Low
    ( -5.0,   0.0,  12.0, 0.2),   # D3 Center-Left / High
    (  8.0,   0.0,  -6.0, 0.2),   # D4 Center-Right / Low
    ( 20.0,  15.0,  14.0, 0.3),   # D5 Mid-Right / High
    ( 35.0,   0.0,  -8.0, 0.4),   # D6 Far-Right / Low
]

# --- 1. Cloud Density Check at Intercept ---
print(f"=== TEST 1: CLOUD PARTICLE DENSITY AT INTERCEPT (t = {DROP_LEAD_TIME_S:.1f}s) ===")
density_pass = True
for idx, (dx, dy, dz, delay) in enumerate(dispensers, start=1):
    elapsed = DROP_LEAD_TIME_S - delay
    r = PLUME_RADIUS_INIT_M + PLUME_SPREAD_RATE_MS * elapsed
    volume_m3 = (4.0 / 3.0) * np.pi * (r ** 3)
    density_mg_m3 = (PAYLOAD_MASS_KG * 1e6) / volume_m3
    status = "PASS" if density_mg_m3 >= LETHAL_DENSITY_THRESHOLD_MG_M3 else "FAIL"
    if status == "FAIL":
        density_pass = False
    print(f"  D{idx}: r={r:.1f} m | vol={volume_m3:,.0f} m^3 | density={density_mg_m3:.1f} mg/m^3 -> {status}")

# --- 2. Monte Carlo Intercept Probability ---
print("\n=== TEST 2: MONTE CARLO INTERCEPT RATE (1,000 TRIALS) ===")
hits = 0
for _ in range(N_TRIALS):
    actual_wind_ms = (NOMINAL_WIND_MPH + rng.normal(0, WIND_GUST_STD_MPH)) * 0.44704
    actual_t = max(1.0, DROP_LEAD_TIME_S + rng.normal(0, TIMING_JITTER_STD_S))

    target_x = rng.uniform(-TARGET_EVASION_LAT_M, TARGET_EVASION_LAT_M)
    target_z = TARGET_ALT_M + rng.uniform(-TARGET_EVASION_ALT_M, TARGET_EVASION_ALT_M)

    hit_this_trial = False
    for dx, dy, dz, delay in dispensers:
        elapsed = max(0.0, actual_t - delay)
        cloud_x = (-wind_drift_x + dx) + actual_wind_ms * actual_t
        cloud_z = (TARGET_ALT_M + dz) - DESCENT_RATE_MS * elapsed
        cloud_r = PLUME_RADIUS_INIT_M + PLUME_SPREAD_RATE_MS * elapsed

        dist = np.hypot(target_x - cloud_x, target_z - cloud_z)
        if dist <= cloud_r:
            hit_this_trial = True
            break

    if hit_this_trial:
        hits += 1

hit_rate_pct = (hits / N_TRIALS) * 100.0
mc_pass = hit_rate_pct >= 70.0
print(f"  Hits: {hits}/{N_TRIALS} ({hit_rate_pct:.1f}%) -> {'PASS' if mc_pass else 'FAIL'} (target >= 70%)")

# --- Final Verdict ---
print("\n=== OVERALL SHAREABILITY VERDICT ===")
if density_pass and mc_pass:
    print("  PASS: Ready to share as a validated conceptual brief (TRL 2-3).")
else:
    print("  NEEDS TUNING: Adjust DROP_LEAD_TIME_S, PAYLOAD_MASS_KG, or dispenser spacing before publishing.")
