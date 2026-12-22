# Findings: Trip Unit Economics and Cancellation Leakage Model

Data note: SIMULATED data only, fixed seed 7, 12,000 simulated
bookings. Prices, payout shares, and costs are stated assumptions,
not Chauffit company data.

## Headline numbers

- Cancellation rate is 12.8% of bookings.
- A completed trip earns INR 175 contribution on average,
  a 14.3% margin on net fare, after driver payout, payment fee,
  insurance, support, verification amortisation, and CAC amortisation.
- Cancellation leakage totals INR 264,677 in the simulation,
  equal to 14.5% of all contribution earned on
  completed trips. Net value per booking after leakage is
  INR 130.
- Break-even headroom looks comfortable only on average: driver payout
  is 68.9% of gross fare, and a payout rise of about
  13.9 percentage points wipes out average trip
  contribution. The average hides thin segments, which is where pricing
  and payout decisions actually bite.

## Segment read: fare size is not the same as value

- Best segment per booking is Day hire outstation at INR
  543 net per booking after leakage, with a
  11.2% cancel rate.
- Weakest is Office commute at INR 12 net per
  booking and a 12.0% cancel rate.
- Night out trips look attractive on fare (INR 1,738
  average net fare, INR 257
  contribution when completed) but cancel at 18.8%,
  so leakage per booking of INR 38 drags
  net value down to INR 171 per booking.
- Airport transfer is the opposite profile: INR
  132 contribution per completed
  trip and only 8.6% cancellations, because
  pre-booked, high intent trips rarely cancel. Protecting airport
  reliability is worth more than chasing extra night-out volume.

## Leakage is a stage problem, not a volume problem

- rider cancel late is the largest leakage pool:
  27.3% of cancellations but
  42.5% of leakage rupees, at INR
  269 per event.
- Driver cancels are 21.0% of
  cancellations and 30.5% of leakage.
  They also carry a trust cost the model does not price: a rider whose
  verified driver cancels before an airport run may not return.
- Early rider cancels are frequent but cheap, because the slot can be
  resold. Policy should target late-stage behaviour, not punish early
  changes of plan.

## Levers, sized

- Cutting driver cancels by one third saves about INR 26,879
  per 12,000 bookings in this simulation, before any retention benefit.
- Raising late-cancel fee recovery from 10% to 20% of net fare recovers
  about INR 54,408 per 12,000 bookings, but must be tested
  against repeat-rider churn before rollout.
- Discounts are paid by the platform in this model while driver payout
  is on gross fare, so a 15% discount on a thin-margin segment can
  erase contribution. Discount guardrails should be segment specific.

## Founder's office read

- Dashboard metrics: contribution per completed trip, net value per
  booking after leakage, cancel rate by stage, and leakage rupees by
  segment. Reporting only completed-trip margin overstates health by
  roughly the 14% leakage drag found here.
- Order of work: reduce driver cancels first (matching quality,
  standby cover at peaks), then late-cancel policy, then price and
  payout experiments inside the break-even headroom.

## Method and limits

- Simulated bookings across five segments with segment price per hour,
  payout share, lead time, peak surge, and discounts. Cancellation
  probability depends on segment, lead time, and peak timing.
- Contribution includes payment fee, insurance, support, verification
  amortisation, and CAC amortisation. Fixed costs, driver incentives
  beyond payout, and refund goodwill beyond stated amounts are excluded.
- With real data, the same structure would use booking, assignment,
  cancellation timestamp, refund, and payout records, and would add
  repeat-rider value lost after a driver cancel.
