# Contributing

The most valuable contribution is a new attack or a new defense.

## Add an attack scenario

1. Add the archetype population in `src/validator_gauntlet/scenarios.py`
   (`_population`) and its per-epoch behavior in `epoch_submissions`.
2. Register it in `SCENARIOS` with a one-line description.
3. Add a test proving which mechanisms it beats and which catch it.

## Add a scoring mechanism

A mechanism is one function: submissions in, non-negative weights summing
to 1 out. Add it in `src/validator_gauntlet/mechanisms.py`, register it in
`MECHANISMS` and `MECHANISM_DESCRIPTIONS`, and add a test for the attack it
is designed to stop.

## Ground rules

- Deterministic: same seed, same numbers. No unseeded randomness, no
  network, no wall-clock dependence.
- Zero runtime dependencies beyond the Python 3.10+ standard library.
- Honest numbers: if a defense only earns a WARN, the report says WARN.
- Run `python -m unittest discover -s tests -v` before opening a PR.
