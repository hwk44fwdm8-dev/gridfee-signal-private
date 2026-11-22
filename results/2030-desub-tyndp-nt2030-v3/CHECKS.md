# V3 checks and status

All requested hours have finite outputs, none missing/infeasible; all 30 pieces
exit 1 for preserved post-solve reference-validation failures. **Not validated.**
Status count, summed hours, validation-only failure count:

```text
STATUS 30 8736 30
```

Unserved: 6,323 hours, 39.425343712 TWh, comprising 22.321084412 TWh German
internal and 17.104259300 TWh unmet boundary exports. Signal coverage: 2,413 h.
Nodal conservation residual from reconstructed inputs: maximum 0.00000041 MW.
The conservative local-capacity lower bound never exceeds actual bus shedding
by more than 0.01 MW.

Runtime: first piece 83.00 s, maximum resident set 6,474,492 KiB. All pieces:
77.46–107.56 s, peak RSS 6,325,832–6,495,100 KiB. Three concurrent workers,
31 GiB RAM, 8 CPUs, no swap; BLAS and OMP one thread each. The first piece was
checked before starting the other 29. Exact commands/timings are under logs/.

## Helpers and packaging

```text
All checks passed!
5 files already formatted
1 passed in 0.33s
OUTPUT ARCHIVE CHECK: PASS 15 tables; largest stored file 76277160 bytes
```

The helper test verifies that voltage annotation precedes the distribution-path
script and both precede shares, using synthetic inputs without running solves.
Comparison generation and saved-output unserved reconstruction also completed.
Shell syntax and git diff whitespace checks exited successfully without output.
Archive check streams each stored table, reconstructing split gzip, and compares
the original byte size and SHA-256 manifest; every stored file is <100 MB.

## Headless public-main viewer

Public viewer source eedcd70, existing public repo dependency venv. An initial
invocation with the backcast-only v2 venv had `ModuleNotFoundError: No module
named 'streamlit'`; corrected to the already provisioned public dependency venv,
without modifying dependencies or viewer code. Result with viewer-network/:

```text
PUBLIC MAIN VIEWER: PASS results/2030-desub-tyndp-nt2030-v3: 8736 solved hours; 2413 signal hours; 520 modeled buses
```

No UI/visual testing. Bare-mode Streamlit context warnings are expected. The
legacy-compatible viewer network has 520 buses and 977 lines, including the
280 MW Siems–Lübeck path and explicit voltage-split boundaries. The annotated
pre-split input network remains separately retained in network/.

## Controlled v3-v2 comparison

Input check: fresh shares/raw files byte-identical; zones/hours unchanged;
original line parameters/endpoints equal within CSV tolerance 1e-9. Source diff
between grid commits only adds the path CSV and its application script.

Total modeled shedding reduction: **0.553142 TWh**. SE4 boundary: 0.548767 →
0.181787 TWh; Siems 380: 0.108354 → 0.013065 TWh; Herrenwyk/Baltic Cable:
0.075991 → 0.000345 TWh. Siems 220/Lübeck 220 remain zero. See
baltic_comparison.csv for exact MWh/hours/prices and COMPARISON.md for all runs.
This measures this assumed path's modeled effect, not its real-world rating.

Added path is at its 280 MW limit in 1,781 hours. Absolute transported energy
1.212705 TWh; signed Siems→Lübeck -0.570429 TWh, i.e. net imports toward Siems.
SE4 pre-solve clipping is unchanged, so the reduction is not altered schedules.
