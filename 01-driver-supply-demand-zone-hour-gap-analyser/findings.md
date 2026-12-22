# Findings: Driver Supply-Demand Zone and Hour Gap Analyser

Data note: SIMULATED data only, fixed seed 42, 28 simulated days,
82,757 simulated trip requests across 10 Delhi and Gurugram zones.
This is not Chauffit company data.

## Headline numbers

- Overall fill rate is 70.8% (24,163 unfulfilled of 82,757 requests).
- The problem is concentrated, not general: the worst 10 zone-hour cells
  hold 17.3% of all unfulfilled requests and the worst 20 hold
  28.4%, out of 240 zone-hour cells.
- Worst single cell: IGI Airport Corridor at 04:00, fill rate
  46.1%, 650 unfulfilled requests
  in 28 days, capacity per request 0.54.
- Weakest zone overall: Hauz Khas Village at 49.7% fill,
  against Rohini at 80.3%.

## Where the gap actually is

- Evening peak 17:00 to 21:00 produces 35.2% of all unfulfilled
  requests. Fill rate in that window is 64.1% against
  73.5% outside it, so adding drivers evenly across the day
  would spend money where the marketplace already clears.
- Late night 22:00 to 02:00 fill rate is 58.3%. Hauz Khas Village
  in that window fills only 55.3%: nightlife demand peaks
  exactly when driver supply falls away, which is a scheduling and
  incentive problem, not a total headcount problem.
- IGI Airport Corridor 03:00 to 06:00 fills 56.1%. Early
  airport trips are high intent and usually pre-booked, so this gap is
  the cheapest to fix with advance roster commitments rather than
  on-demand surge supply.

## Supply that is in the wrong place

- Weekend office zones run at about 59% utilisation of
  supplied capacity, leaving roughly 2,485 surplus
  driver-hours across the simulated weekends. The marketplace is short
  of drivers at 18:00 in office corridors and long of drivers on
  weekend mornings in the same corridors.

## What a small reallocation buys

- Shifting 50 driver-hours per day into the worst 20 zone-hour cells
  recovers an estimated 1,095 trips over 28 days in this
  simulation, at 0.85 trips per driver-hour and 92% acceptance.
- Shifting 100 driver-hours per day recovers an estimated 2,190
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
