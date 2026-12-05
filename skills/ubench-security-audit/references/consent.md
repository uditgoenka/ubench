# Consent and model disclosure

The consent gate runs before any audit step. `python3 $S/consent.py check FOLDER` prints the
disclosure once; the script remembers the answer inside the run folder.

## What the disclosure says

The user hears this before anything runs:

- For this audit to run properly, use the model named by the disclosure (default "a capable
  model that stays stable through long runs"; set `UBENCH_AUDIT_MODEL` to name another).
- A mid-run model switch, ban or downgrade can leave evidence half-kept.
- The audit starts only after the user understands the risk and confirms.

On their yes, run `python3 $S/consent.py yes FOLDER`; on a no, `asked`, and the audit stops.
The disclosure repeats every run: consent is per-run, never saved across runs, because the
risk is per-run. When the answer cannot be saved, the gate stays silent and the skill asks
in chat instead; it never nags.

## Why a model gate on a security audit

An audit feeds source, configs and secrets-shaped strings to the model that runs it. A model
that mid-way switches, bans, or downgrades can leave an audit half-run with evidence half-kept.
The disclosure puts that risk in front of the user before anything runs, and the run folder
records the answer next to the findings.

## The authorization gate beside it

Model consent is not authorization. Both are needed, in this order:

1. The user confirms in-scope targets, out-of-scope targets, staging default, and a
   maintenance window in writing. This lands in `00-scope.md`.
2. The user confirms the model disclosure.
3. Only then does Phase 2 start.

A no at either gate stops the run. The folder keeps whatever was written before the stop, and
nothing else runs.
