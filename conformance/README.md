# Unified conformance package

Run `python -B conformance/check.py` and
`python -B -m unittest discover -s conformance/tests -v` from the repository root.
Use Python 3.11+ and `pip install -r conformance/requirements.txt`.

Public contracts live under `static/schemas`, `static/examples`, and
`static/conformance`. The checker supports only explicitly registered observations.
Synthetic vector tests validate the checker. The additional `acid/run.py` runs
actual local reference HTTP/storage and roleplay probes with separate stores; it
does not implement production sandbox agents or prove multi-vendor conformance.
External traces use `check.py --trace FILE`; JSON findings retain evidence IDs.
No models or historical cohorts are invoked. `package-lock.json` fingerprints
the exact contracts consumed by sandbox integration.
