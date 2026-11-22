# Execution checks

These check consistency and reproducibility, **not validation of the model**.
All 30 pieces had post-solve validation failures; see logs/*-validation.md.

```text
All checks passed!
5 files already formatted
4 passed in 0.78s
```

Commands: Ruff check and format check over the five Python helpers in this
directory, `bash -n run.sh restore_dispatch.sh`, and
`pytest results/2030-desub-tyndp-nt2030/test_pipeline.py` from private repo root.

```text
Piece status count 30 finite solved hours 8736 validation-only exits 30
Joined 30 pieces to /home/ubuntu/work/desub2030/run-296b0d4/joined
OUTPUT ARCHIVE CHECK: PASS 15 tables match uncompressed SHA-256 manifest (including reconstructed dispatch)
Largest stored file bytes 76267185
```

Actual public-main viewer revision `eedcd70` was imported using PYTHONPATH and
its `_load` function called headlessly, without changing viewer code:

```text
PUBLIC MAIN VIEWER: PASS /home/ubuntu/work/desub2030/joined: 8756 solved hours; 6406 signal hours; 516 modeled buses
PUBLIC MAIN VIEWER: PASS /home/ubuntu/repos/gridfee-signal-private/results/2030-desub-tyndp-nt2030: 8736 solved hours; 2045 signal hours; 516 modeled buses
```

For example, with the public environment's viewer extras installed:

```bash
PYTHONPATH=$HOME/repos/gridfee-signal-viewer-main/src \
  $HOME/repos/gridfee-signal/.venv/bin/python check_viewer.py \
  network "$HOME/work/desub2030/joined" .
```

Streamlit's expected bare-mode `missing ScriptRunContext` warnings appeared;
no UI was rendered or visually tested. The dependency environment was present.
Archive check used streaming SHA-256 over all decompressed CSV outputs and the
reconstructed dispatch gzip, compared against OUTPUT-MANIFEST.json. `gzip -t`
also passed for the reconstructed dispatch archive.
