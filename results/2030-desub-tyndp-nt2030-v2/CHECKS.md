# V2 checks and execution status

All 30 pieces produced exact requested timestamps and finite solver tables:

```text
STATUS 30 8736 30
```

Columns above: piece count, solved hours, validation-only exit-1 count. There
were no missing/infeasible solver hours. **This is not model validation:** the
original CLI's reference validation fails after solving, retained under logs/.
Unserved load remains in 6,328 h, 39.978485849 TWh (22.509069 TWh German internal,
17.469416 TWh unmet boundary exports). Signal exists in 2,408 served hours.

First piece wall time 81.54 s, peak RSS 6,466,320 KiB. Across all pieces, wall
times 74.27–102.13 s, peak RSS 6,323,984–6,478,072 KiB. Three concurrent pieces,
31 GiB RAM/8 CPUs/no swap; BLAS and OMP each limited to one thread.

Ruff check, Ruff format check, shell syntax, and helper synthetic tests:

```text
All checks passed!
7 files already formatted
4 passed in 0.87s
```

The public-main eedcd70 viewer cannot open the annotated raw input network:

```text
gridfee.network.loader.NetworkConfigError: .../network/lines.csv: missing columns [], unknown columns ['voltage_kv']
```

It predates voltage metadata and automatic voltage-boundary reconstruction.
`viewer-network/` contains the identical solved electrical network, with explicit
split endpoints and legacy-compatible columns. Using that network, the actual
public-main `_load` headless check succeeds. No UI/visual testing performed.
Streamlit bare-mode warnings are expected and unrelated to dependency setup.

Archive verification covers all 15 original joined CSV payload hashes and sizes,
including the split dispatch gzip; individual stored files are below 100 MB.
Large files retain GitHub's advisory >50 MiB warnings but meet its hard limit.

```text
PUBLIC MAIN VIEWER: PASS results/2030-desub-tyndp-nt2030-v2: 8736 solved hours; 2408 signal hours; 520 modeled buses
OUTPUT ARCHIVE CHECK: PASS 15 tables; largest stored file 76218020 bytes
```
