"""The unit of the harness's power-report rates (ranged_dps, spell_dps, melee_dps), for the fight models.

mawPowerReport gives damage per `power_unit_ticks` recovery ticks (100 since the MAW sync of 2026-12-06, 60 before);
each harness row says it, with the raw delays in ticks (melee_delay_ticks, bow_delay_ticks, spell_recovery_ticks). A
blow or a cast is rate x its ticks / the unit. Until 2026-12-11 realfight.py and sim.py multiplied the rate by the delay
in seconds (ticks / 60), which was right for the old unit only: every December run read bows and spells 1.67x too
strong (README, "The power unit").

check() measures the unit again through MAW's attack resolver and stops the run when the rows' declared unit disagrees
with it: the report's melee rate x the melee delay in ticks over the resolver's mean melee blow (emp_melee_per_attack,
a landed blow) x the melee hit chance is the unit, case by case within the crit and rounding noise; the median over the
run's rows must lie within TOLERANCE of the declared unit. Measured on the rows up to PLAIN_LEVEL (all rows when a run
has fewer than 20 of them): the two agree there within a few per cent on every difficulty, while later characters'
report counts more than the resolver's blow on the B-tier target (the ratio drifts to 1.3-2 from stage 200 on Madness,
whatever the unit), which would hide the unit.
"""
import statistics

TOLERANCE = 0.15
PLAIN_LEVEL = 120


def per_attack(rate, ticks, row):
    """The damage of one blow or cast whose power-report rate is `rate` and whose recovery is `ticks`."""
    return rate*ticks/row['power_unit_ticks']


def measured_unit(row):
    """The unit this row's melee rate implies through the resolver's blow, or None without a melee blow."""
    blow = row.get('emp_melee_per_attack', 0)*row.get('my_hit_melee', 0)
    if blow <= 0 or row.get('melee_dps', 0) <= 0 or row.get('melee_delay_ticks', 0) <= 0:
        return None
    return row['melee_dps']*row['melee_delay_ticks']/blow


def check(rows, what='harness rows'):
    """Stops (SystemExit) when the rows lack the unit, declare more than one, or the resolver disagrees with it."""
    rows = list(rows)
    missing = [r.get('id', '?') for r in rows if 'power_unit_ticks' not in r]
    if missing:
        raise SystemExit(f'{what}: {len(missing)} rows without power_unit_ticks (e.g. {missing[0]}): they come from a '
                         'harness older than 2026-12-11; rerun solo_harness')
    declared = {r['power_unit_ticks'] for r in rows}
    if len(declared) != 1:
        raise SystemExit(f'{what}: rows declare different power units {sorted(declared)}')
    unit = declared.pop()
    plain = [r for r in rows if r.get('level', 0) <= PLAIN_LEVEL]
    measured = [m for m in (measured_unit(r) for r in (plain if len(plain) >= 20 else rows)) if m is not None]
    if not measured:
        return unit, None
    median = statistics.median(measured)
    if abs(median/unit - 1) > TOLERANCE:
        raise SystemExit(f'{what}: the power report is per {unit} ticks by the harness, but through the resolver its '
                         f'melee rate is per {median:.1f} ticks (median of {len(measured)} rows): the unit and the '
                         'scale disagree')
    return unit, median
