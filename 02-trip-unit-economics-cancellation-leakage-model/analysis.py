"""
Trip Unit Economics and Cancellation Leakage Model
Chauffit context: on-demand verified drivers for a customer's own car,
Delhi and Gurugram marketplace.

IMPORTANT: All data in this project is SIMULATED with a fixed seed.
It is not Chauffit company data. The point is to show trip unit
economics, cancellation leakage by stage and segment, and the
break-even levers a founder's office dashboard should track.

Run: python3 analysis.py
Outputs: segment_economics.csv, cancellation_leakage.csv, findings.md
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 7
rng = np.random.default_rng(SEED)
OUT = Path(__file__).resolve().parent
N = 12000  # simulated bookings

# Segment assumptions: share, billed hours, price per hour in INR,
# driver payout share of fare, cancellation profile.
SEGMENTS = {
    # name: (share, mean_hours, price_per_hour, payout_share)
    "Airport transfer": (0.20, 2.2, 449, 0.68),
    "Office commute": (0.28, 1.6, 399, 0.70),
    "Night out": (0.18, 3.4, 499, 0.72),
    "Day hire outstation": (0.10, 8.0, 349, 0.66),
    "Errands and family": (0.24, 2.6, 379, 0.69),
}
names = list(SEGMENTS)
shares = np.array([SEGMENTS[s][0] for s in names])
shares = shares / shares.sum()
segment = rng.choice(names, size=N, p=shares)

mean_hours = np.array([SEGMENTS[s][1] for s in segment])
price_hr = np.array([SEGMENTS[s][2] for s in segment], dtype=float)
payout_share = np.array([SEGMENTS[s][3] for s in segment])

hours = np.clip(rng.normal(mean_hours, 0.28 * mean_hours), 0.75, 12)
lead_hours = np.clip(rng.lognormal(mean=1.1, sigma=1.0, size=N), 0.1, 96)
is_peak = rng.random(N) < 0.34
surge = np.where(is_peak, rng.uniform(1.0, 1.35, N), 1.0)
discount = np.where(rng.random(N) < 0.22, rng.uniform(0.05, 0.20, N), 0.0)

fare = hours * price_hr * surge
fare_net = fare * (1 - discount)
driver_payout = fare * payout_share  # payout on gross fare, discount hits platform
# Variable costs per completed trip, INR.
payment_fee = 0.02 * fare_net
insurance = 28 + 6 * hours
support_cost = rng.normal(34, 9, N).clip(12, 80)
verification_amortised = np.full(N, 18.0)  # driver verification spread per trip
cac_amortised = np.where(rng.random(N) < 0.30, 145.0, 22.0)  # first trips carry CAC

# Cancellation model: probability rises with short lead time, peak
# hours, and night-out segment; falls for pre-booked airport trips.
base_cancel = {
    "Airport transfer": 0.06, "Office commute": 0.10, "Night out": 0.17,
    "Day hire outstation": 0.08, "Errands and family": 0.11,
}
p_cancel = np.array([base_cancel[s] for s in segment], dtype=float)
p_cancel += np.where(lead_hours < 1, 0.09, 0.0)
p_cancel += np.where(is_peak, 0.04, 0.0)
p_cancel -= np.where(lead_hours > 12, 0.03, 0.0)
p_cancel = np.clip(p_cancel, 0.02, 0.45)
cancelled = rng.random(N) < p_cancel

# Cancellation stage for cancelled bookings.
# Early rider cancel is cheap. Late rider cancel and driver cancel leak.
stage = np.full(N, "completed", dtype=object)
idx = np.where(cancelled)[0]
stage[idx] = rng.choice(
    ["rider_cancel_early", "rider_cancel_late", "driver_cancel", "rider_no_show"],
    size=len(idx), p=[0.42, 0.28, 0.20, 0.10])

completed = stage == "completed"
contribution_completed = (
    fare_net - driver_payout - payment_fee - insurance
    - support_cost - verification_amortised - cac_amortised)

# Leakage per cancelled booking: lost contribution (what the trip
# would have earned), plus refunds and driver compensation, minus
# any cancellation fee collected.
would_have_earned = np.clip(contribution_completed, 0, None)
cancel_fee = np.zeros(N)
refund_cost = np.zeros(N)
driver_comp = np.zeros(N)
late = stage == "rider_cancel_late"
early = stage == "rider_cancel_early"
drv = stage == "driver_cancel"
noshow = stage == "rider_no_show"
cancel_fee[late] = 0.10 * fare_net[late]
cancel_fee[noshow] = 0.20 * fare_net[noshow]
driver_comp[late] = 200
driver_comp[noshow] = 250
driver_comp[drv] = 0
refund_cost[drv] = 45   # support and rebooking effort on driver cancels
refund_cost[early] = 8  # near-zero handling cost

leakage = np.where(cancelled,
                   would_have_earned + refund_cost + driver_comp - cancel_fee,
                   0.0)
# Early cancels often get rebooked, so only part of the contribution is lost.
leakage = np.where(early, 0.35 * would_have_earned + refund_cost, leakage)

df = pd.DataFrame({
    "segment": segment, "hours": hours.round(2), "lead_hours": lead_hours.round(2),
    "is_peak": is_peak, "fare_net_inr": fare_net.round(0),
    "driver_payout_inr": driver_payout.round(0), "stage": stage,
    "contribution_if_completed_inr": contribution_completed.round(0),
    "leakage_inr": leakage.round(0),
})
df.to_csv(OUT / "simulated_bookings_sample.csv", index=False)

# Segment economics: contribution per completed trip and per booking.
seg_rows = []
for s in names:
    d = df[df.segment == s]
    c = d[d.stage == "completed"]
    seg_rows.append({
        "segment": s, "bookings": len(d),
        "cancel_rate_pct": round(100 * (d.stage != "completed").mean(), 1),
        "avg_fare_net_inr": round(c.fare_net_inr.mean(), 0),
        "contribution_per_completed_inr": round(c.contribution_if_completed_inr.mean(), 0),
        "contribution_margin_pct": round(
            100 * c.contribution_if_completed_inr.sum() / c.fare_net_inr.sum(), 1),
        "leakage_per_booking_inr": round(d.leakage_inr.mean(), 0),
        "net_per_booking_inr": round(
            (c.contribution_if_completed_inr.sum() - d.leakage_inr.sum()) / len(d), 0),
    })
seg = pd.DataFrame(seg_rows).sort_values("net_per_booking_inr", ascending=False)
seg.to_csv(OUT / "segment_economics.csv", index=False)

# Leakage by cancellation stage.
stage_rows = []
for st in ["rider_cancel_early", "rider_cancel_late", "driver_cancel", "rider_no_show"]:
    d = df[df.stage == st]
    stage_rows.append({
        "stage": st, "bookings": len(d),
        "share_of_cancels_pct": round(100 * len(d) / max(cancelled.sum(), 1), 1),
        "avg_leakage_inr": round(d.leakage_inr.mean(), 0),
        "total_leakage_inr": int(d.leakage_inr.sum()),
        "share_of_leakage_pct": round(100 * d.leakage_inr.sum() / df.leakage_inr.sum(), 1),
    })
stg = pd.DataFrame(stage_rows).sort_values("total_leakage_inr", ascending=False)
stg.to_csv(OUT / "cancellation_leakage.csv", index=False)

cancel_rate = 100 * cancelled.mean()
comp = df[df.stage == "completed"]
avg_contrib = comp.contribution_if_completed_inr.mean()
margin = 100 * comp.contribution_if_completed_inr.sum() / comp.fare_net_inr.sum()
total_leakage = df.leakage_inr.sum()
total_contrib = comp.contribution_if_completed_inr.sum()
leakage_vs_contrib = 100 * total_leakage / total_contrib
net_per_booking = (total_contrib - total_leakage) / N

best = seg.iloc[0]
worst = seg.iloc[-1]
night = seg[seg.segment == "Night out"].iloc[0]
airport = seg[seg.segment == "Airport transfer"].iloc[0]
top_stage = stg.iloc[0]
driver_cancel = stg[stg.stage == "driver_cancel"].iloc[0]
late_stage = stg[stg.stage == "rider_cancel_late"].iloc[0]

# Sensitivity 1: cut driver cancels by one third through better
# matching and standby cover. Recovered value is leakage avoided.
save_driver = driver_cancel.total_leakage_inr / 3
# Sensitivity 2: raise late-cancel fee recovery from 25% to 40% of fare.
late_fare = df.loc[df.stage == "rider_cancel_late", "fare_net_inr"].sum()
save_fee = 0.10 * late_fare
# Sensitivity 3: break-even payout share. Contribution hits zero when
# payout rises by avg contribution as a share of gross fare.
gross_fare_completed = (fare[completed]).mean()
breakeven_payout_lift_pp = 100 * avg_contrib / gross_fare_completed
current_payout_pct = 100 * driver_payout[completed].sum() / fare[completed].sum()

findings = f"""# Findings: Trip Unit Economics and Cancellation Leakage Model

Data note: SIMULATED data only, fixed seed {SEED}, {N:,} simulated
bookings. Prices, payout shares, and costs are stated assumptions,
not Chauffit company data.

## Headline numbers

- Cancellation rate is {cancel_rate:.1f}% of bookings.
- A completed trip earns INR {avg_contrib:,.0f} contribution on average,
  a {margin:.1f}% margin on net fare, after driver payout, payment fee,
  insurance, support, verification amortisation, and CAC amortisation.
- Cancellation leakage totals INR {total_leakage:,.0f} in the simulation,
  equal to {leakage_vs_contrib:.1f}% of all contribution earned on
  completed trips. Net value per booking after leakage is
  INR {net_per_booking:,.0f}.
- Break-even headroom looks comfortable only on average: driver payout
  is {current_payout_pct:.1f}% of gross fare, and a payout rise of about
  {breakeven_payout_lift_pp:.1f} percentage points wipes out average trip
  contribution. The average hides thin segments, which is where pricing
  and payout decisions actually bite.

## Segment read: fare size is not the same as value

- Best segment per booking is {best.segment} at INR
  {best.net_per_booking_inr:,.0f} net per booking after leakage, with a
  {best.cancel_rate_pct:.1f}% cancel rate.
- Weakest is {worst.segment} at INR {worst.net_per_booking_inr:,.0f} net per
  booking and a {worst.cancel_rate_pct:.1f}% cancel rate.
- Night out trips look attractive on fare (INR {night.avg_fare_net_inr:,.0f}
  average net fare, INR {night.contribution_per_completed_inr:,.0f}
  contribution when completed) but cancel at {night.cancel_rate_pct:.1f}%,
  so leakage per booking of INR {night.leakage_per_booking_inr:,.0f} drags
  net value down to INR {night.net_per_booking_inr:,.0f} per booking.
- Airport transfer is the opposite profile: INR
  {airport.contribution_per_completed_inr:,.0f} contribution per completed
  trip and only {airport.cancel_rate_pct:.1f}% cancellations, because
  pre-booked, high intent trips rarely cancel. Protecting airport
  reliability is worth more than chasing extra night-out volume.

## Leakage is a stage problem, not a volume problem

- {top_stage.stage.replace('_', ' ')} is the largest leakage pool:
  {top_stage.share_of_cancels_pct:.1f}% of cancellations but
  {top_stage.share_of_leakage_pct:.1f}% of leakage rupees, at INR
  {top_stage.avg_leakage_inr:,.0f} per event.
- Driver cancels are {driver_cancel.share_of_cancels_pct:.1f}% of
  cancellations and {driver_cancel.share_of_leakage_pct:.1f}% of leakage.
  They also carry a trust cost the model does not price: a rider whose
  verified driver cancels before an airport run may not return.
- Early rider cancels are frequent but cheap, because the slot can be
  resold. Policy should target late-stage behaviour, not punish early
  changes of plan.

## Levers, sized

- Cutting driver cancels by one third saves about INR {save_driver:,.0f}
  per {N:,} bookings in this simulation, before any retention benefit.
- Raising late-cancel fee recovery from 10% to 20% of net fare recovers
  about INR {save_fee:,.0f} per {N:,} bookings, but must be tested
  against repeat-rider churn before rollout.
- Discounts are paid by the platform in this model while driver payout
  is on gross fare, so a 15% discount on a thin-margin segment can
  erase contribution. Discount guardrails should be segment specific.

## Founder's office read

- Dashboard metrics: contribution per completed trip, net value per
  booking after leakage, cancel rate by stage, and leakage rupees by
  segment. Reporting only completed-trip margin overstates health by
  roughly the {leakage_vs_contrib:.0f}% leakage drag found here.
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
"""
(OUT / "findings.md").write_text(findings)
print(findings)
