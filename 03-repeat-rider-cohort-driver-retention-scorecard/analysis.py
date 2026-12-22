"""
Repeat Rider Cohort and Driver Retention Scorecard
Chauffit context: on-demand verified drivers for a customer's own car,
Delhi and Gurugram marketplace.

IMPORTANT: All data in this project is SIMULATED with a fixed seed.
It is not Chauffit company data. The point is to show repeat rider
cohorts, driver retention, and a simple churn-risk scorecard a
founder's office team could act on weekly.

Run: python3 analysis.py
Outputs: rider_cohorts.csv, driver_scorecard_summary.csv, findings.md
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 123
rng = np.random.default_rng(SEED)
OUT = Path(__file__).resolve().parent

# ---------------- Riders: six monthly signup cohorts ----------------
# Each rider has a latent type. Frequent users repeat often, occasional
# users repeat sometimes, one-and-done users rarely return. First-trip
# experience (driver cancel, late arrival) shifts repeat probability.
COHORT_MONTHS = ["2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06"]
riders = []
rider_id = 0
for ci, month in enumerate(COHORT_MONTHS):
    n = int(900 * (1.12 ** ci))  # growing acquisition, simulated
    # Later cohorts are slightly lower intent as acquisition widens.
    p_freq = max(0.16 - 0.012 * ci, 0.08)
    p_occ = 0.44
    types = rng.choice(["frequent", "occasional", "one_and_done"],
                       size=n, p=[p_freq, p_occ, 1 - p_freq - p_occ])
    for t in types:
        rider_id += 1
        bad_first = rng.random() < 0.09  # driver cancel or serious delay
        if t == "frequent":
            lam_90 = 7.5
        elif t == "occasional":
            lam_90 = 2.2
        else:
            lam_90 = 0.25
        if bad_first:
            lam_90 *= 0.35
        trips_90 = 1 + rng.poisson(lam_90)  # includes first trip
        # Split repeat trips across 30, 60, 90 day windows.
        repeats = trips_90 - 1
        r30 = rng.binomial(repeats, 0.45) if repeats > 0 else 0
        rest = repeats - r30
        r60 = rng.binomial(rest, 0.55) if rest > 0 else 0
        r90 = rest - r60
        avg_fare = rng.normal(1050, 320)
        riders.append({
            "rider_id": rider_id, "cohort": month, "rider_type": t,
            "bad_first_trip": bad_first, "trips_90d": trips_90,
            "repeat_30d": int(r30 > 0), "repeat_60d": int((r30 + r60) > 0),
            "repeat_90d": int(repeats > 0),
            "revenue_90d_inr": round(trips_90 * max(avg_fare, 350), 0),
        })
R = pd.DataFrame(riders)

cohort = (R.groupby("cohort", as_index=False)
            .agg(riders=("rider_id", "count"),
                 repeat_30d_pct=("repeat_30d", lambda s: round(100 * s.mean(), 1)),
                 repeat_60d_pct=("repeat_60d", lambda s: round(100 * s.mean(), 1)),
                 repeat_90d_pct=("repeat_90d", lambda s: round(100 * s.mean(), 1)),
                 trips_per_rider_90d=("trips_90d", lambda s: round(s.mean(), 2)),
                 revenue_per_rider_90d_inr=("revenue_90d_inr", lambda s: round(s.mean(), 0))))
cohort.to_csv(OUT / "rider_cohorts.csv", index=False)

overall_repeat30 = 100 * R.repeat_30d.mean()
overall_repeat90 = 100 * R.repeat_90d.mean()
first, last = cohort.iloc[0], cohort.iloc[-1]
bad = R[R.bad_first_trip]
good = R[~R.bad_first_trip]
bad_repeat90 = 100 * bad.repeat_90d.mean()
good_repeat90 = 100 * good.repeat_90d.mean()
bad_rev = bad.revenue_90d_inr.mean()
good_rev = good.revenue_90d_inr.mean()

# Concentration: top decile of riders by trips.
R_sorted = R.sort_values("trips_90d", ascending=False)
top_decile = R_sorted.head(int(0.10 * len(R)))
top_decile_trip_share = 100 * top_decile.trips_90d.sum() / R.trips_90d.sum()
top_decile_rev_share = 100 * top_decile.revenue_90d_inr.sum() / R.revenue_90d_inr.sum()
freq = R[R.rider_type == "frequent"]
freq_share_riders = 100 * len(freq) / len(R)
freq_share_trips = 100 * freq.trips_90d.sum() / R.trips_90d.sum()

# Value of fixing first-trip experience: lift bad-first riders to the
# good-first revenue level.
recoverable_per_1000 = 1000 * (len(bad) / len(R)) * (good_rev - bad_rev)

# ---------------- Drivers: retention and churn-risk scorecard -------
N_DRIVERS = 650
tenure_months = rng.gamma(shape=2.2, scale=3.2, size=N_DRIVERS).clip(0.3, 24)
base_rating = np.clip(rng.normal(4.62, 0.22, N_DRIVERS), 3.6, 5.0)
weekly_trips = np.clip(rng.normal(16, 6, N_DRIVERS), 2, 38)
acceptance = np.clip(rng.normal(0.86, 0.10, N_DRIVERS), 0.45, 0.99)
days_since_last_trip = rng.gamma(shape=1.6, scale=2.4, size=N_DRIVERS).clip(0, 30)
earnings_cv = np.clip(rng.normal(0.34, 0.14, N_DRIVERS), 0.05, 0.95)  # volatility
rating_trend = rng.normal(0, 0.09, N_DRIVERS)  # change over last month

# Simulated churn in next 30 days: driven by inactivity, low and
# falling rating, low acceptance, volatile earnings, short tenure.
logit = (-3.1
         + 0.24 * days_since_last_trip
         - 1.70 * (base_rating - 4.6)
         - 6.0 * rating_trend
         - 3.2 * (acceptance - 0.86)
         + 2.3 * (earnings_cv - 0.34)
         - 0.09 * tenure_months
         - 0.04 * weekly_trips)
p_churn = 1 / (1 + np.exp(-logit))
churned = rng.random(N_DRIVERS) < p_churn

D = pd.DataFrame({
    "driver_id": range(1, N_DRIVERS + 1),
    "tenure_months": tenure_months.round(1),
    "rating": base_rating.round(2),
    "rating_trend_30d": rating_trend.round(3),
    "weekly_trips": weekly_trips.round(1),
    "acceptance_rate": acceptance.round(2),
    "days_since_last_trip": days_since_last_trip.round(1),
    "earnings_volatility_cv": earnings_cv.round(2),
    "churned_next_30d": churned.astype(int),
})

# Transparent scorecard: points a founder's office analyst can explain.
def risk_points(d):
    pts = pd.Series(0, index=d.index, dtype=float)
    pts += np.where(d.days_since_last_trip >= 7, 30,
             np.where(d.days_since_last_trip >= 4, 18,
               np.where(d.days_since_last_trip >= 2, 8, 0)))
    pts += np.where(d.rating < 4.3, 20, np.where(d.rating < 4.5, 10, 0))
    pts += np.where(d.rating_trend_30d < -0.08, 15,
             np.where(d.rating_trend_30d < -0.03, 7, 0))
    pts += np.where(d.acceptance_rate < 0.70, 15,
             np.where(d.acceptance_rate < 0.80, 7, 0))
    pts += np.where(d.earnings_volatility_cv > 0.55, 10,
             np.where(d.earnings_volatility_cv > 0.42, 5, 0))
    pts += np.where(d.tenure_months < 2, 10, 0)
    return pts

D["risk_score"] = risk_points(D)
D["risk_band"] = pd.cut(D.risk_score, bins=[-1, 14, 29, 44, 200],
                        labels=["Low", "Watch", "High", "Critical"])
D.to_csv(OUT / "driver_scorecard.csv", index=False)

band = (D.groupby("risk_band", observed=True, as_index=False)
          .agg(drivers=("driver_id", "count"),
               churn_rate_pct=("churned_next_30d", lambda s: round(100 * s.mean(), 1)),
               avg_weekly_trips=("weekly_trips", lambda s: round(s.mean(), 1)),
               avg_rating=("rating", lambda s: round(s.mean(), 2))))
band["driver_share_pct"] = (100 * band.drivers / band.drivers.sum()).round(1)
band.to_csv(OUT / "driver_scorecard_summary.csv", index=False)

overall_churn = 100 * D.churned_next_30d.mean()
high_crit = D[D.risk_band.isin(["High", "Critical"])]
high_crit_share = 100 * len(high_crit) / len(D)
high_crit_churn_capture = 100 * high_crit.churned_next_30d.sum() / max(D.churned_next_30d.sum(), 1)
low = D[D.risk_band == "Low"]
low_churn = 100 * low.churned_next_30d.mean()
crit = band[band.risk_band == "Critical"]
crit_churn = float(crit.churn_rate_pct.iloc[0]) if len(crit) else float("nan")
crit_drivers = int(crit.drivers.iloc[0]) if len(crit) else 0

# New-driver early churn: tenure under 2 months.
new_drivers = D[D.tenure_months < 2]
new_churn = 100 * new_drivers.churned_next_30d.mean()
tenured = D[D.tenure_months >= 6]
tenured_churn = 100 * tenured.churned_next_30d.mean()

# What saving 1 in 4 high-risk drivers is worth in weekly trips kept.
saved_drivers = 0.25 * high_crit.churned_next_30d.sum()
saved_weekly_trips = saved_drivers * high_crit.weekly_trips.mean()

findings = f"""# Findings: Repeat Rider Cohort and Driver Retention Scorecard

Data note: SIMULATED data only, fixed seed {SEED}, {len(R):,} simulated
riders in six monthly cohorts and {N_DRIVERS} simulated drivers.
This is not Chauffit company data.

## Rider cohorts: growth is diluting quality

- Overall, {overall_repeat30:.1f}% of riders repeat within 30 days and
  {overall_repeat90:.1f}% repeat within 90 days.
- The {first.cohort} cohort repeats at {first.repeat_90d_pct:.1f}% within
  90 days with {first.trips_per_rider_90d:.2f} trips per rider. The
  {last.cohort} cohort repeats at {last.repeat_90d_pct:.1f}% with
  {last.trips_per_rider_90d:.2f} trips per rider, while cohort size grew
  from {int(first.riders):,} to {int(last.riders):,}. Acquisition is
  scaling faster than rider quality, so headline rider growth
  overstates marketplace health.
- Revenue per rider in 90 days falls from INR
  {first.revenue_per_rider_90d_inr:,.0f} in {first.cohort} to INR
  {last.revenue_per_rider_90d_inr:,.0f} in {last.cohort} in this simulation.

## First trip experience is a retention lever

- Riders with a bad first trip (driver cancel or serious delay, 9% of
  riders in the simulation) repeat within 90 days at
  {bad_repeat90:.1f}%, against {good_repeat90:.1f}% for riders with a
  clean first trip.
- Their 90-day revenue per rider is INR {bad_rev:,.0f} against INR
  {good_rev:,.0f}. Closing that gap is worth roughly INR
  {recoverable_per_1000:,.0f} of 90-day revenue per 1,000 new riders in
  this simulation, which prices reliability work in rupees.

## Concentration risk

- The top 10% of riders by trips generate {top_decile_trip_share:.1f}% of
  trips and {top_decile_rev_share:.1f}% of 90-day revenue.
- Frequent-type riders are {freq_share_riders:.1f}% of riders but
  {freq_share_trips:.1f}% of trips. Losing a small number of frequent
  riders, or the drivers they trust, hurts far more than losing the
  same number of one-time riders. A favourite-driver feature is a
  retention product, not a nice-to-have, in an own-car model where
  trust in the person driving your car is the product.

## Driver retention scorecard

- Simulated 30-day driver churn is {overall_churn:.1f}% overall.
- The transparent risk score (inactivity, rating level and trend,
  acceptance, earnings volatility, short tenure) concentrates risk:
  High and Critical bands are {high_crit_share:.1f}% of drivers but
  capture {high_crit_churn_capture:.1f}% of churners. Low band churn is
  {low_churn:.1f}%, Critical band churn is {crit_churn:.1f}% across
  {crit_drivers} drivers.
- New drivers churn fastest: tenure under 2 months churns at
  {new_churn:.1f}% in 30 days against {tenured_churn:.1f}% for drivers
  with 6 or more months. Onboarding and first-month earnings stability
  matter more than generic engagement messages.
- Saving one in four would-be churners in the High and Critical bands
  keeps about {saved_drivers:.0f} drivers and roughly
  {saved_weekly_trips:.0f} weekly trips of supply in this simulation,
  which connects retention work directly to the zone and hour gaps in
  the supply-demand project.

## Founder's office read

- Weekly dashboard: repeat rate by cohort at 30, 60, and 90 days,
  trips and revenue per rider by cohort, bad-first-trip rate, driver
  churn by risk band, and new-driver 60-day survival.
- Act on the scorecard in order: call Critical band drivers first,
  fix earnings volatility with minimum-trip guarantees in thin zones,
  and pair new drivers with high-demand hours in their first month.
- Do not judge acquisition on signups. Judge it on 90-day repeat rate
  and revenue per rider by cohort, or growth will quietly dilute the
  marketplace.

## Method and limits

- Riders were simulated by latent type (frequent, occasional,
  one-and-done) with cohort quality drifting down as acquisition
  grows, and a bad-first-trip penalty on repeat behaviour.
- Driver churn was simulated from inactivity, rating, rating trend,
  acceptance, earnings volatility, tenure, and weekly trips. The
  scorecard is a transparent points model, not a trained classifier,
  so every point can be explained to an operations team.
- With real data, the same structure would use signup, trip, rating,
  payout, and driver activity records, validate the scorecard on a
  holdout month, and test interventions on a control group.
"""
(OUT / "findings.md").write_text(findings)
print(findings)
