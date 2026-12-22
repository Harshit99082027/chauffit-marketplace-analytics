# Chauffit Founder's Office Analytics Projects

Three marketplace analytics projects built for Harsh's application to
Chauffit, an on-demand verified drivers for your own car service in
Delhi and Gurugram, for a Founder's Office Intern role.

## Data honesty note

Every dataset here is SIMULATED with a fixed seed and clearly
labelled as simulated in each project. No Chauffit company data was
used, and no numbers here should be presented as Chauffit's actual
performance. The projects demonstrate method: marketplace analytics,
supply-demand and zone/hour gaps, trip unit economics, cancellation
leakage, repeat rider cohorts, driver retention, and founder's
office dashboards.

## Projects

### 1. Driver Supply-Demand Zone and Hour Gap Analyser

Folder: `01-driver-supply-demand-zone-hour-gap-analyser/`

Simulated 28 days and 82,757 requests across 10 Delhi and Gurugram
zones. Overall fill rate is 70.8%, but the worst 20 of 240 zone-hour
cells hold 28.4% of unfulfilled requests, the evening peak produces
35.2% of unfulfilled requests, and Hauz Khas Village fills only
49.7%. Shifting about 3% of daily driver-hours into the worst cells
recovers an estimated 2,190 trips over 28 days, so roster design
comes before hiring.

### 2. Trip Unit Economics and Cancellation Leakage Model

Folder: `02-trip-unit-economics-cancellation-leakage-model/`

Simulated 12,000 bookings across five segments. A completed trip
earns INR 175 contribution, but cancellation leakage of INR 264,677
equals 14.5% of total contribution, leaving INR 130 net per booking.
Day hire outstation nets INR 543 per booking while office commute
nets only INR 12, and late rider cancels are 42.5% of leakage
rupees, so segment pricing and late-stage cancellation policy are
the levers.

### 3. Repeat Rider Cohort and Driver Retention Scorecard

Folder: `03-repeat-rider-cohort-driver-retention-scorecard/`

Simulated 7,302 riders in six cohorts and 650 drivers. Ninety-day
repeat rate falls from 62.7% to 55.9% as cohorts grow, a bad first
trip cuts repeat rate from 61.7% to 39.8% (worth about INR 128,272
per 1,000 new riders), and a transparent driver risk scorecard puts
80.6% of churners in its High and Critical bands, which are 34.2%
of drivers.

## How the three projects connect

Supply gaps cause driver cancels and late arrivals. Those damage
first-trip experience and repeat rider cohorts. Cancellations also
leak contribution directly. So the founder's office dashboard should
track fill rate by zone and hour, net value per booking after
cancellation leakage, repeat rate by cohort, and driver churn by
risk band together, not as separate reports.

## Running the projects

Each project folder has an `analysis.py` with a fixed seed, a
`README.md`, a `findings.md` with computed numbers, and CSV outputs.
Run any project with `python3 analysis.py` inside its folder. Needs
pandas and numpy. Rerunning reproduces the same numbers.
