# Repeat Rider Cohort and Driver Retention Scorecard

Repeat rider cohorts and driver retention project for Chauffit, an
on-demand verified drivers for your own car service in Delhi and
Gurugram. Built for a Founder's Office Intern application.

## Data honesty note

All data is SIMULATED with a fixed seed (123). This is not Chauffit
company data. The value of the project is the method: cohort repeat
rates, first-trip experience effects, and a transparent driver
churn-risk scorecard an operations team can act on weekly.

## Question

Is growth bringing riders who repeat, what does a bad first trip
cost, and which drivers are about to churn while there is still
time to save them?

## Method

- Simulated 7,302 riders in six monthly signup cohorts with growing
  cohort size and slowly diluting rider quality, across frequent,
  occasional, and one-and-done rider types.
- Tracked repeat rate at 30, 60, and 90 days, trips per rider, and
  revenue per rider by cohort. A bad first trip (driver cancel or
  serious delay, 9% of riders) cuts repeat behaviour.
- Simulated 650 drivers with tenure, rating and rating trend,
  acceptance rate, days since last trip, earnings volatility, and
  weekly trips. Thirty-day churn is simulated from those signals.
- Built a transparent points scorecard, not a black box model:
  inactivity, rating level and trend, acceptance, earnings
  volatility, and short tenure each add points, grouped into Low,
  Watch, High, and Critical risk bands.

## Key findings (simulated)

- Overall 43.3% of riders repeat within 30 days and 59.6% within
  90 days, but cohort quality is diluting as acquisition grows: the
  2026-01 cohort repeats at 62.7% within 90 days with 3.10 trips per
  rider, while the larger 2026-06 cohort repeats at 55.9% with 2.69
  trips per rider. Revenue per rider in 90 days falls from INR
  3,234 to INR 2,762. Headline rider growth overstates marketplace
  health.
- First-trip experience is a priced retention lever: riders with a
  bad first trip repeat within 90 days at 39.8% against 61.7% for a
  clean first trip, and their 90-day revenue per rider is INR 1,855
  against INR 3,191. Closing that gap is worth roughly INR 128,272
  of 90-day revenue per 1,000 new riders in the simulation.
- Concentration risk is real: the top 10% of riders generate 31.7%
  of trips and 31.1% of 90-day revenue. Frequent riders are 13.0% of
  riders but 35.3% of trips, so a favourite-driver feature is a
  retention product in an own-car model where trust in the person
  driving your car is the product.
- Simulated 30-day driver churn is 5.5%. The scorecard concentrates
  risk: High and Critical bands are 34.2% of drivers but capture
  80.6% of churners. Critical band churn is 14.3% against 0.0% in
  the Low band.
- New drivers churn fastest: tenure under 2 months churns at 11.1%
  in 30 days against 3.4% for drivers with 6 or more months.
  Onboarding and first-month earnings stability matter more than
  generic engagement messages.
- Saving one in four would-be churners in the High and Critical
  bands keeps about 7 drivers and roughly 115 weekly trips of
  supply, which connects retention work directly to zone and hour
  supply gaps.

## How I would explain it in an interview

"I looked at both sides of retention together because in this
marketplace they cause each other: a driver cancel on a first trip
cuts 90-day repeat rate from 61.7% to 39.8% in my simulation, and
that gap is worth about INR 128,272 per 1,000 new riders, so
reliability has a rupee value. On cohorts, growth is diluting
quality, with 90-day repeat falling from 62.7% to 55.9% as cohorts
grow, so I would judge acquisition on repeat rate and revenue per
rider by cohort, not signups. On drivers, I built a points scorecard
instead of a black box model so operations can see exactly why a
driver is flagged: inactivity, falling rating, volatile earnings,
short tenure. High and Critical bands capture 80.6% of churners, so
the team calls those drivers first. With real data I would validate
the scorecard on a holdout month and test interventions against a
control group before scaling them."

## Files

- `analysis.py`: simulation and analysis, fixed seed, rerunnable.
- `findings.md`: full findings with computed numbers.
- `rider_cohorts.csv`: repeat rates, trips, and revenue per rider
  by signup cohort.
- `driver_scorecard_summary.csv`: drivers, churn rate, trips, and
  rating by risk band.
- `driver_scorecard.csv`: driver level simulated scorecard.

Run with: `python3 analysis.py` (needs pandas and numpy).

## Limits

Simulated rider types, cohort drift, and churn drivers. The
scorecard is a transparent points model, not a trained classifier,
and its capture rate will be lower on real data. Real analysis
needs signup, trip, rating, payout, and driver activity records,
holdout validation, and controlled intervention tests.
