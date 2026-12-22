# Trip Unit Economics and Cancellation Leakage Model

Trip unit economics and cancellation leakage project for Chauffit,
an on-demand verified drivers for your own car service in Delhi and
Gurugram. Built for a Founder's Office Intern application.

## Data honesty note

All data is SIMULATED with a fixed seed (7). Prices, payout shares,
and costs are stated assumptions, not Chauffit company data. The
value of the project is the method: contribution per completed trip,
net value per booking after cancellation leakage, and break-even
headroom by segment.

## Question

Which trip segments actually make money once cancellations are
priced in, and where does cancellation leakage leak the most rupees?

## Method

- Simulated 12,000 bookings across five segments: airport transfer,
  office commute, night out, day hire outstation, and errands and
  family, each with its own billed hours, price per hour, and driver
  payout share.
- Contribution per completed trip deducts driver payout, payment
  fee, insurance, support cost, driver verification amortisation,
  and CAC amortisation from net fare. Discounts are borne by the
  platform while payout is on gross fare.
- Cancellation probability depends on segment, lead time, and peak
  timing. Each cancellation is assigned a stage: early rider cancel,
  late rider cancel, driver cancel, or rider no-show.
- Leakage per cancellation is lost contribution plus driver
  compensation and handling cost, minus any cancellation fee
  collected. Early cancels lose only part of the contribution
  because the slot can be resold.

## Key findings (simulated)

- Cancellation rate is 12.8% of bookings. A completed trip earns
  INR 175 contribution on average, a 14.3% margin on net fare.
- Cancellation leakage totals INR 264,677, equal to 14.5% of all
  contribution earned on completed trips. Net value per booking
  after leakage is INR 130. Reporting only completed-trip margin
  overstates marketplace health by roughly that 14.5% drag.
- Fare size is not value. Day hire outstation is the best segment at
  INR 543 net per booking after leakage. Office commute, the volume
  segment, nets only INR 12 per booking at a 3.8% contribution
  margin, so small payout or discount changes erase it.
- Night out trips carry a high fare (INR 1,738 average net fare,
  INR 257 contribution when completed) but cancel at 18.8%, dragging
  net value to INR 171 per booking. Airport transfer is the opposite
  profile: INR 132 contribution per completed trip and only 8.6%
  cancellations, because pre-booked high intent trips rarely cancel.
- Leakage is a stage problem, not a volume problem. Late rider
  cancels are 27.3% of cancellations but 42.5% of leakage rupees at
  INR 269 per event. Early rider cancels are 42.8% of cancellations
  but only 18.6% of leakage. Policy should target late-stage
  behaviour, not punish early changes of plan.
- Driver cancels are 21.0% of cancellations and 30.5% of leakage,
  plus an unpriced trust cost when a verified driver cancels before
  an airport run. Cutting driver cancels by one third saves about
  INR 26,879 per 12,000 bookings in the simulation.
- Break-even headroom looks comfortable only on average: payout is
  68.9% of gross fare and a rise of about 13.9 percentage points
  wipes out average contribution, but office commute has almost no
  headroom at all.

## How I would explain it in an interview

"I modelled unit economics per booking, not per completed trip,
because a marketplace earns nothing on a cancelled booking but still
pays driver compensation and support cost. In my simulation a
completed trip earns INR 175, but cancellation leakage eats 14.5% of
total contribution, so net value per booking is INR 130. The segment
insight is that office commute looks like the core product but nets
only INR 12 per booking, while day hire nets INR 543, so pricing,
discount, and payout decisions have to be segment specific. On
cancellations, late rider cancels are 42.5% of leakage rupees, so I
would fix late-stage policy and driver-cancel matching before
touching early-cancel rules. With real data I would use booking,
assignment, cancellation timestamp, refund, and payout records, and
add the repeat-rider value lost after a driver cancel, which this
model flags but does not price."

## Files

- `analysis.py`: simulation and analysis, fixed seed, rerunnable.
- `findings.md`: full findings with computed numbers.
- `segment_economics.csv`: cancel rate, contribution, margin,
  leakage, and net value per booking by segment.
- `cancellation_leakage.csv`: leakage by cancellation stage.
- `simulated_bookings_sample.csv`: booking level simulated data.

Run with: `python3 analysis.py` (needs pandas and numpy).

## Limits

Assumed prices, payout shares, and costs. Fixed costs, driver
incentives beyond payout, goodwill refunds beyond stated amounts,
and churn after a bad cancellation are excluded. Real analysis
needs actual fare, payout, refund, and support cost records.
