# Building construction time

The Buildings planner sums base construction seconds for each selected upgrade
stage. The 395 stage durations were checked against the eight linked building
tables in `buildings-data.js` on 27 November 2026. The War Academy catalogue starts
at FC1: its initial two-second construction is outside the existing planner scope.

Each plan can save `timing: {speed, reduction}` alongside its existing rows and
view in `fox_building_plan`. Missing timing settings default to zero, preserving
legacy plans. No database schema change or migration is required.

Adjusted seconds = base seconds × (1 − direct reduction / 100) ÷
(1 + construction speed bonus / 100). Players enter their total speed bonus and
any effective, separate direct time reduction; do not enter the same benefit twice.
The estimate assumes these settings apply when every selected stage starts.
Alliance help, free completion, and elapsed time are excluded. This is the
speedup duration to complete all selected work immediately, not calendar time;
parallel construction queues do not halve it. Prerequisites must be added to the
plan explicitly, consistent with the resource estimate.

The existing target review includes Construction Speedups. The total is rounded
up to a whole minute, then divided by 1,440 for the Backpack's days unit. It
replaces that target after confirmation and never subtracts Have or changes it.
Fractional days are accepted only for this speedup item; crystal targets remain
nonnegative integers. The preview displays days, hours and minutes, while the
Backpack retains its existing decimal-day input formatting.

Run `node tools/test-building-time.cjs`, `tools/test_building_time.py`, and the
standard desktop/phone smoke suite before publishing.
