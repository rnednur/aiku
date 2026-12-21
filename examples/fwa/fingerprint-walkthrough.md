# Illustrative FWA premise fingerprint: separate observations from conclusions

Synthetic, author-created teaching scenario; no actual address, customer,
session identifiers or real measurements. This is a proposed OKF investigation
view, not a new executable fingerprint schema or a customer/churn model.

## Scope

The private harness would resolve a pseudonymized premise and gateway to an
effective installation/model scenario, local-network link, cellular session,
traffic-bearing cell/carrier and actual directional service path. Keep valid
intervals and uncertainty; when devices or serving resources change, preserve
lineage instead of joining all history to current inventory.

Separate these observations throughout the history:

| Window (illustrative) | Qualified service evidence | Candidate AIKU | What remains unknown |
| --- | --- | --- | --- |
| Before install | Candidate model forecasts service distribution for an indoor scenario | `fwa.exp.qualification-calibration-gap` | Actual placement, active busy-hour delivery and actual serving candidate are not yet observed; do not assess eligibility from this alone |
| First verified install | Existing matched radio/observed service and candidate forecast differ under comparable scope | `fwa.exp.qualification-calibration-gap` | Independent corroboration and alternative checks may still be missing |
| Later interval | Local wireless client delivery is impaired while independently qualified WAN boundary is observed | `fwa.exp.home-wifi-bottleneck` | Specific local cause (coverage, airtime, capability or mesh backhaul) needs further evidence |
| Busy reference contrast | Matched active-demand cohort shows degraded service during apparent resource pressure | `fwa.exp.busy-hour-capacity` | Need independent allocation, delivery, RF, local and path comparison |
| Missing interval | Service telemetry unavailable, no independently confirmed outage or idle state | `fwa.exp.unobserved-service-window` | Actual service state is unknown, never converted to success or failure |
| Follow-up | Device/network state recovers but eligible useful service follow-up is incomplete | `fwa.exp.service-restoration-gap` | Actual restoration is unknown |

These independent illustrative windows do not imply all hypotheses are true for
one real premise. The three pinned example observations have only symptom and
initial observation flags; their plans preserve e2/e3 as unknown. A production
harness must acquire approved evidence independently before deriving flags.

## Suggested time-series representation (not implemented)

For each qualified observation keep: scoped pseudonymous relationships,
effective interval, actual exposure and demand, measurement method/boundaries,
known successful/degraded/late/lost outcomes where applicable, unknown coverage,
candidate hypotheses, independently corroborated/refuted flags, source/version,
and review status. Track technical service exposure rather than assigning churn,
personal satisfaction or a business priority score. Customer/business policy
remains external.

Try:
- [Qualification calibration](../recipes/fwa-qualification-calibration.md)
- [Home Wi-Fi boundary](../recipes/fwa-home-wifi-boundary.md)
- [Busy-hour capacity](../recipes/fwa-busy-hour-capacity.md)
