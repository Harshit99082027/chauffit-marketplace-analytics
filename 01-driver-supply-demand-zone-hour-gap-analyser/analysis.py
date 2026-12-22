"""
Driver Supply-Demand Zone and Hour Gap Analyser
Chauffit context: on-demand verified drivers for a customer's own car,
Delhi and Gurugram marketplace.

IMPORTANT: All data in this project is SIMULATED with a fixed seed.
It is not Chauffit company data. The point is to show marketplace
analytics method: supply-demand, zone/hour gaps, and a founder's
office dashboard view of where driver-hours should move.

Run: python3 analysis.py
Outputs: zone_hour_summary.csv, zone_summary.csv, findings.md
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 42
rng = np.random.default_rng(SEED)
OUT = Path(__file__).resolve().parent

# Zone archetypes drive different hour profiles.
# base_requests: mean requests per hour at the zone's peak hour, weekday.
# supply_bias: >1 means drivers over-supply the zone relative to demand.
ZONES = [
    # name, archetype, base_requests, supply_bias
    ("Connaught Place", "office_retail", 46, 1.05),
    ("Cyber City Gurugram", "office", 58, 0.92),
    ("Golf Course Road Gurugram", "office_residential", 34, 0.88),
    ("Hauz Khas Village", "nightlife", 30, 0.82),
    ("Saket", "residential_retail", 26, 1.02),
    ("Rohini", "residential", 22, 1.18),
    ("Dwarka", "residential", 24, 1.12),
    ("Karol Bagh", "retail", 28, 1.08),
    ("Lajpat Nagar", "residential_retail", 25, 1.00),
    ("IGI Airport Corridor", "airport", 40, 0.90),
]

# Hour-of-day demand multipliers by archetype (0 to 23).
def hour_profile(archetype):
    h = np.arange(24)
    if archetype in ("office", "office_retail", "office_residential"):
        # Morning inbound, sharper evening outbound peak.
        p = (0.08
             + 0.55 * np.exp(-((h - 9) ** 2) / 3.0)
             + 1.00 * np.exp(-((h - 18.5) ** 2) / 2.5)
             + 0.35 * np.exp(-((h - 13) ** 2) / 4.0))
    elif archetype == "nightlife":
        # Late evening peak, meaningful demand after midnight.
        p = (0.35 * np.exp(-((h - 0.5) ** 2) / 2.0)
             + 0.10
             + 0.45 * np.exp(-((h - 20) ** 2) / 4.0)
             + 1.00 * np.exp(-((h - 23) ** 2) / 2.0))
    elif archetype == "airport":
        # Early morning departures and late night arrivals.
        p = (0.75 * np.exp(-((h - 4) ** 2) / 3.0)
             + 0.45
             + 0.65 * np.exp(-((h - 23) ** 2) / 3.0)
             + 0.30 * np.exp(-((h - 10) ** 2) / 6.0))
    elif archetype == "retail":
        p = 0.10 + 0.85 * np.exp(-((h - 16) ** 2) / 10.0) + 0.45 * np.exp(-((h - 12) ** 2) / 6.0)
    else:  # residential variants: morning out, evening return, weekend errands
        p = (0.08
             + 0.70 * np.exp(-((h - 8.5) ** 2) / 3.0)
             + 0.85 * np.exp(-((h - 19) ** 2) / 4.0)
             + 0.40 * np.exp(-((h - 11) ** 2) / 6.0))
    return p / p.max()

DAYS = 28  # four full weeks, simulated

rows = []
for day in range(DAYS):
    is_weekend = (day % 7) >= 5
    # A few simulated rain or event days lift demand and cut supply.
    shock = rng.choice([1.0, 1.0, 1.0, 1.18, 0.92])
    for name, archetype, base, bias in ZONES:
        profile = hour_profile(archetype)
        for hour in range(24):
            weekend_factor = 1.0
            if is_weekend:
                if archetype in ("office", "office_retail", "office_residential"):
                    weekend_factor = 0.38
                elif archetype == "nightlife":
                    weekend_factor = 1.55
                elif archetype in ("retail", "residential_retail"):
                    weekend_factor = 1.30
                elif archetype == "residential":
                    weekend_factor = 1.12
            lam = base * profile[hour] * weekend_factor * shock
            requests = rng.poisson(max(lam, 0.05))

            # Driver supply: drivers chase expected demand but with a lag
            # and a home-zone bias, so supply does not fully track peaks.
            expected = base * profile[hour] * (0.55 + 0.45 * weekend_factor)
            # Drivers are scarce late at night even where demand exists.
            night_penalty = 0.62 if hour in (0, 1, 2, 3, 4) else 1.0
            # Evening peak penalty: many drivers end shifts before the
            # 17:00 to 21:00 demand peak, so supply lags the peak.
            peak_penalty = 0.74 if 17 <= hour <= 20 else 1.0
            # One driver-hour can serve about 0.85 requests on average
            # because trips in own-car model run longer than cab trips.
            driver_hours = rng.normal(
                loc=expected * bias * night_penalty * peak_penalty / 0.85,
                scale=max(1.2, 0.14 * expected),
            )
            driver_hours = max(driver_hours, 0.0)

            capacity = driver_hours * 0.85
            # Acceptance falls when the zone is stretched.
            stretch = requests / capacity if capacity > 0 else 3.0
            accept_rate = np.clip(0.97 - 0.10 * max(stretch - 1.0, 0), 0.72, 0.97)
            fulfilled = int(min(requests, np.floor(capacity * accept_rate + rng.normal(0, 0.4))))
            fulfilled = max(fulfilled, 0)
            unfulfilled = requests - fulfilled
            # ETA proxy in minutes: rises sharply as supply thins.
            eta = 7 + 16 * max(stretch - 0.8, 0) + rng.normal(0, 0.6)
            rows.append({
                "day": day + 1, "is_weekend": is_weekend, "zone": name,
                "archetype": archetype, "hour": hour, "requests": requests,
                "driver_hours": round(driver_hours, 2),
                "fulfilled": fulfilled, "unfulfilled": unfulfilled,
                "eta_min_proxy": round(max(eta, 4.0), 1),
            })

df = pd.DataFrame(rows)
df["fill_rate"] = np.where(df.requests > 0, df.fulfilled / df.requests, np.nan)
df["supply_demand_ratio"] = np.where(
    df.requests > 0, df.driver_hours * 0.85 / df.requests, np.nan)

# Zone x hour summary: the core founder's office dashboard table.
zh = (df.groupby(["zone", "hour"], as_index=False)
        .agg(requests=("requests", "sum"), fulfilled=("fulfilled", "sum"),
             unfulfilled=("unfulfilled", "sum"),
             driver_hours=("driver_hours", "sum"),
             eta_min_proxy=("eta_min_proxy", "mean")))
zh["fill_rate_pct"] = (100 * zh.fulfilled / zh.requests).round(1)
zh["capacity_per_request"] = (zh.driver_hours * 0.85 / zh.requests).round(2)
zh["eta_min_proxy"] = zh.eta_min_proxy.round(1)
zh = zh.sort_values("unfulfilled", ascending=False)
zh.to_csv(OUT / "zone_hour_summary.csv", index=False)

zone = (df.groupby("zone", as_index=False)
          .agg(requests=("requests", "sum"), fulfilled=("fulfilled", "sum"),
               unfulfilled=("unfulfilled", "sum"),
               driver_hours=("driver_hours", "sum")))
zone["fill_rate_pct"] = (100 * zone.fulfilled / zone.requests).round(1)
zone["unfulfilled_share_pct"] = (100 * zone.unfulfilled / zone.unfulfilled.sum()).round(1)
zone = zone.sort_values("fill_rate_pct")
zone.to_csv(OUT / "zone_summary.csv", index=False)

total_req = int(df.requests.sum())
total_unf = int(df.unfulfilled.sum())
overall_fill = 100 * df.fulfilled.sum() / total_req

# Concentration: how much leakage sits in the worst zone-hours.
top10 = zh.head(10)
top10_share = 100 * top10.unfulfilled.sum() / total_unf
top20_share = 100 * zh.head(20).unfulfilled.sum() / total_unf

# Peak window leakage, 17:00 to 21:00.
peak = df[df.hour.between(17, 20)]
peak_share = 100 * peak.unfulfilled.sum() / total_unf
peak_fill = 100 * peak.fulfilled.sum() / peak.requests.sum()
offpeak = df[~df.hour.between(17, 20)]
offpeak_fill = 100 * offpeak.fulfilled.sum() / offpeak.requests.sum()

# Late night nightlife and airport gaps.
late = df[df.hour.isin([22, 23, 0, 1])]
late_fill = 100 * late.fulfilled.sum() / late.requests.sum()
hk_late = df[(df.zone == "Hauz Khas Village") & df.hour.isin([22, 23, 0, 1])]
hk_late_fill = 100 * hk_late.fulfilled.sum() / hk_late.requests.sum()
airport_early = df[(df.zone == "IGI Airport Corridor") & df.hour.between(3, 5)]
airport_fill = 100 * airport_early.fulfilled.sum() / airport_early.requests.sum()

# Weekend office surplus: driver-hours that could be redeployed.
wknd_office = df[df.is_weekend & df.archetype.str.contains("office")]
wknd_util = wknd_office.fulfilled.sum() / max(wknd_office.driver_hours.sum() * 0.85, 1)
surplus_hours = wknd_office.driver_hours.sum() - wknd_office.fulfilled.sum() / 0.85

# Reallocation estimate: moving driver-hours into the worst zone-hours.
# Each added driver-hour recovers up to 0.85 trips at 92% acceptance,
# capped by unfulfilled demand in those cells.
def recoverable(shifted_hours_per_day, cells):
    # cells are 28-day totals, so scale shifted hours to 28 days.
    added_capacity = shifted_hours_per_day * DAYS * 0.85 * 0.92
    return min(added_capacity, cells.unfulfilled.sum())

rec_10 = recoverable(50, zh.head(20))
rec_20 = recoverable(100, zh.head(20))

worst = zh.iloc[0]
best_zone = zone.iloc[-1]
worst_zone = zone.iloc[0]

findings = f"""# Findings: Driver Supply-Demand Zone and Hour Gap Analyser

Data note: SIMULATED data only, fixed seed {SEED}, {DAYS} simulated days,
{total_req:,} simulated trip requests across 10 Delhi and Gurugram zones.
This is not Chauffit company data.

## Headline numbers

- Overall fill rate is {overall_fill:.1f}% ({total_unf:,} unfulfilled of {total_req:,} requests).
- The problem is concentrated, not general: the worst 10 zone-hour cells
  hold {top10_share:.1f}% of all unfulfilled requests and the worst 20 hold
  {top20_share:.1f}%, out of 240 zone-hour cells.
- Worst single cell: {worst.zone} at {int(worst.hour):02d}:00, fill rate
  {worst.fill_rate_pct:.1f}%, {int(worst.unfulfilled):,} unfulfilled requests
  in {DAYS} days, capacity per request {worst.capacity_per_request:.2f}.
- Weakest zone overall: {worst_zone.zone} at {worst_zone.fill_rate_pct:.1f}% fill,
  against {best_zone.zone} at {best_zone.fill_rate_pct:.1f}%.

## Where the gap actually is

- Evening peak 17:00 to 21:00 produces {peak_share:.1f}% of all unfulfilled
  requests. Fill rate in that window is {peak_fill:.1f}% against
  {offpeak_fill:.1f}% outside it, so adding drivers evenly across the day
  would spend money where the marketplace already clears.
- Late night 22:00 to 02:00 fill rate is {late_fill:.1f}%. Hauz Khas Village
  in that window fills only {hk_late_fill:.1f}%: nightlife demand peaks
  exactly when driver supply falls away, which is a scheduling and
  incentive problem, not a total headcount problem.
- IGI Airport Corridor 03:00 to 06:00 fills {airport_fill:.1f}%. Early
  airport trips are high intent and usually pre-booked, so this gap is
  the cheapest to fix with advance roster commitments rather than
  on-demand surge supply.

## Supply that is in the wrong place

- Weekend office zones run at about {100*wknd_util:.0f}% utilisation of
  supplied capacity, leaving roughly {surplus_hours:,.0f} surplus
  driver-hours across the simulated weekends. The marketplace is short
  of drivers at 18:00 in office corridors and long of drivers on
  weekend mornings in the same corridors.

## What a small reallocation buys

- Shifting 50 driver-hours per day into the worst 20 zone-hour cells
  recovers an estimated {rec_10:,.0f} trips over {DAYS} days in this
  simulation, at 0.85 trips per driver-hour and 92% acceptance.
- Shifting 100 driver-hours per day recovers an estimated {rec_20:,.0f}
  trips over the same period. That is about 3% of daily supplied driver-hours moved, not new
  hiring: fix the worst cells first, then re-measure before hiring
  more drivers.

## Founder's office read

- Dashboard metric to watch daily: fill rate by zone and hour, not a
  single city fill rate. The city average hides the 20 cells that
  cause most lost trips.
- First lever is roster design: evening office peak cover, a late
  night nightlife roster with a night premium, and pre-committed early
  airport cover. Hiring is the second lever, after reallocation.
- Guardrail: moving drivers out of residential zones must not push
  their fill rate below the level where repeat riders churn, so track
  donor-zone fill rate alongside recovered trips.

## Method and limits

- Demand was simulated by zone archetype (office, nightlife, airport,
  residential, retail) with weekday, weekend, and shock-day effects.
  Supply was simulated with a home-zone bias and a late night penalty,
  so supply lags demand at peaks by design.
- One driver-hour serves 0.85 requests, reflecting longer own-car
  trips. Acceptance falls as a zone gets stretched. ETA is a proxy,
  not a measured ETA.
- With real data, the same code structure would use request logs,
  driver online intervals, assignment outcomes, and actual ETAs, and
  would separate pre-booked from on-demand requests.
"""
(OUT / "findings.md").write_text(findings)
print(findings)
