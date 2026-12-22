# Findings: Repeat Rider Cohort and Driver Retention Scorecard

Data note: SIMULATED data only, fixed seed 123, 7,302 simulated
riders in six monthly cohorts and 650 simulated drivers.
This is not Chauffit company data.

## Rider cohorts: growth is diluting quality

- Overall, 43.3% of riders repeat within 30 days and
  59.6% repeat within 90 days.
- The 2026-01 cohort repeats at 62.7% within
  90 days with 3.10 trips per rider. The
  2026-06 cohort repeats at 55.9% with
  2.69 trips per rider, while cohort size grew
  from 900 to 1,586. Acquisition is
  scaling faster than rider quality, so headline rider growth
  overstates marketplace health.
- Revenue per rider in 90 days falls from INR
  3,234 in 2026-01 to INR
  2,762 in 2026-06 in this simulation.

## First trip experience is a retention lever

- Riders with a bad first trip (driver cancel or serious delay, 9% of
  riders in the simulation) repeat within 90 days at
  39.8%, against 61.7% for riders with a
  clean first trip.
- Their 90-day revenue per rider is INR 1,855 against INR
  3,191. Closing that gap is worth roughly INR
  128,272 of 90-day revenue per 1,000 new riders in
  this simulation, which prices reliability work in rupees.

## Concentration risk

- The top 10% of riders by trips generate 31.7% of
  trips and 31.1% of 90-day revenue.
- Frequent-type riders are 13.0% of riders but
  35.3% of trips. Losing a small number of frequent
  riders, or the drivers they trust, hurts far more than losing the
  same number of one-time riders. A favourite-driver feature is a
  retention product, not a nice-to-have, in an own-car model where
  trust in the person driving your car is the product.

## Driver retention scorecard

- Simulated 30-day driver churn is 5.5% overall.
- The transparent risk score (inactivity, rating level and trend,
  acceptance, earnings volatility, short tenure) concentrates risk:
  High and Critical bands are 34.2% of drivers but
  capture 80.6% of churners. Low band churn is
  0.0%, Critical band churn is 14.3% across
  56 drivers.
- New drivers churn fastest: tenure under 2 months churns at
  11.1% in 30 days against 3.4% for drivers
  with 6 or more months. Onboarding and first-month earnings stability
  matter more than generic engagement messages.
- Saving one in four would-be churners in the High and Critical bands
  keeps about 7 drivers and roughly
  115 weekly trips of supply in this simulation,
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
