# Case study: auditing a real subnet snapshot (SN51, lium.io)

On 2026-12-25 we pointed the snapshot auditor at a live subnet instead of
simulated data: SN51 (lium.io), then the top subnet by emission share
(8.52%), metagraph at block ~9,797,420, source
https://taostats.io/subnets/51/metagraph. The extracted snapshot is
[`examples/snapshot.sn51-lium.json`](../examples/snapshot.sn51-lium.json);
reproduce the audit with:

```bash
validator-gauntlet snapshot --file examples/snapshot.sn51-lium.json
```

## What the audit found

```
Snapshot audit — netuid 51, block 9797420, 50 miners
  emission concentration  HHI 0.700  Gini 0.891
  top miner 83.6%   top 5 87.5%   zero-emission 0
  warnings:
    ! emission is highly concentrated (HHI 0.70); a few miners capture the subnet
    ! top miner takes 83.6% of emission
```

One miner (UID 47) holds an incentive share of 0.8518 — about 85% of all
miner incentive on the subnet. The next miner holds 0.015. Of the 50
extracted hotkeys, 43 share the same `5HkV` prefix, consistent with one
operator running many UIDs.

## How to read this (and how not to)

Concentration is a signal, not a verdict. A dominant miner may simply be
the best GPU provider on the subnet, and one operator running many UIDs
may be legitimate capacity. What the audit establishes is the question a
subnet owner should be able to answer: *is this concentration earned
quality, or is the mechanism paying one actor many times for the same
work?* That is exactly what the simulated gauntlet tests before launch —
Sybil clusters, copycats, and colluding sources all produce this shape —
and what duplicate-fingerprint and correlated-answer fields in the
snapshot format are for when an owner exports richer data.

## Caveats

- Partial extraction: 50 of 246 miner entries (69 active miners),
  sorted by stake weight, from the public Taostats page. The dominant
  miner is captured; a high-incentive, low-stake miner beyond page 1
  cannot be ruled out, though incentive shares already sum to ~1.02.
- Values are the table's normalized Incentive column, not TAO/day.
- Hotkeys are truncated as the page displays them.
