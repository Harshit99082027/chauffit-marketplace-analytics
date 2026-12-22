# Driver Supply-Demand Zone and Hour Gap Analyser

Marketplace analytics project for Chauffit, an on-demand verified
drivers for your own car service in Delhi and Gurugram. Built for a
Founder's Office Intern application.

## Data honesty note

All data is SIMULATED with a fixed seed (42). This is not Chauffit
company data and no company data was used. The value of the project
is the method: supply-demand measurement, zone/hour gaps, and a
founder's office dashboard view of where driver-hours should move
before more drivers are hired.

## Question

Where and when does the marketplace fail to fill requests, and is the
fix more drivers, or drivers in different zones and hours?

## Method

- Simulated 28 days and 82,757 trip requests across 10 Delhi and
  Gurugram zones: Connaught Place, Cyber City Gurugram, Golf Course
  Road Gurugram, Hauz Khas Village, Saket, Rohini, Dwarka, Karol
  Bagh, Lajpat Nagar, and the IGI Airport Corridor.
- Each zone has an archetype (office, nightlife, airport, residential,
  retail) with its own hour-of-day demand profile, weekday and
  weekend effects, and occasional shock days.
- Driver supply is simulated with a home-zone bias, a late night
  penalty, and an evening peak penalty, so supply lags demand at
  peaks the way real rosters do.
- One driver-hour serves 0.85 requests, reflecting longer own-car
  trips than cab trips. Acceptance falls as a zone gets stretched.
- Outputs rank all 240 zone-hour cells by unfulfilled requests and
  size a reallocation of driver-hours into the worst cells.

## Key findings (simulated)

- Overall fill rate is 70.8%, but the city average is the wrong
  metric: the worst 20 of 240 zone-hour cells hold 28.4% of all
  24,163 unfulfilled requests.
- Evening peak 17:00 to 21:00 produces 35.2% of all unfulfilled
  requests, at a 64.1% fill rate against 73.5% outside the window.
- Late night is the second failure mode: 22:00 to 02:00 fills only
  58.3%, and Hauz Khas Village is the weakest zone overall at 49.7%
  fill against 80.3% in Rohini. Nightlife demand peaks exactly when
  driver supply falls away.
- The single worst cell is IGI Airport Corridor at 04:00, 46.1% fill
  and 650 unfulfilled requests in 28 days. Early airport trips are
  high intent and usually pre-booked, so advance roster commitments
  fix this more cheaply than on-demand surge supply.
- Weekend office zones run at about 59% utilisation, leaving roughly
  2,485 surplus driver-hours across the simulated weekends. The
  marketplace is short of drivers at 18:00 in office corridors and
  long of drivers on weekend mornings in the same corridors.
- Shifting 100 driver-hours per day, about 3% of daily supplied
  driver-hours, into the worst 20 cells recovers an estimated 2,190
  trips over 28 days in the simulation. Reallocation comes before
  hiring.

## How I would explain it in an interview

"I built this to answer a founder's office question: do we need more
drivers, or drivers at different hours? I simulated demand by zone
archetype because Cyber City at 18:00, Hauz Khas at 23:00, and the
airport corridor at 04:00 are three different marketplaces. The
headline is that fill-rate failure is concentrated: 20 of 240
zone-hour cells hold 28.4% of unfulfilled requests in my simulation,
so a city-level fill rate hides the problem. My recommendation order
is roster design first, meaning evening peak cover, a late night
nightlife roster with a night premium, and pre-committed early
airport cover, and hiring second. With real Chauffit data I would
replace the simulation with request logs, driver online intervals,
and assignment outcomes, split pre-booked from on-demand requests,
and track donor-zone fill rate so reallocation does not create a
new gap in residential zones."

## Files

- `analysis.py`: simulation and analysis, fixed seed, rerunnable.
- `findings.md`: full findings with computed numbers.
- `zone_hour_summary.csv`: all 240 zone-hour cells ranked by
  unfulfilled requests, with fill rate and capacity per request.
- `zone_summary.csv`: zone level fill rate and unfulfilled share.

Run with: `python3 analysis.py` (needs pandas and numpy).

## Limits

Simulated demand and supply, a proxy ETA, and a single trips per
driver-hour assumption. Real analysis must separate pre-booked from
on-demand demand, use actual driver online intervals, and account
for drivers moving between zones after a trip.
