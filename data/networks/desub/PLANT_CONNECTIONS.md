# Reviewed plant terminals

`plant_connections.csv` replaces the lowest-voltage plant placement in
`scripts/build_desub_shares.py`, by MaStR unit ID. `zone_id` is the **onshore
transmission terminal**, after dedicated generator transformers, offshore export
transformers and converters. It is not the generator winding or offshore cable
voltage. Sources and the reason for each entry are recorded in the table.

The default is deliberately conservative: units without a reviewed connection
retain the original lowest connected bus. MaStR `Spannungsebene=348` means
*Höchstspannung*, not specifically 380 kV; it cannot distinguish 220 from 380 kV.
An explicit MaStR location/connection name or another block-specific source is
needed to select between them. Capacity alone is not evidence: Emsland B/C steam
turbines and Gersteinwerk F2/G2 are documented 220 kV connections, despite their
size. The model still approximates unrepresented lower-voltage distribution
connections; these must not be silently promoted to 380 kV.

The table can correct a wrong substation as well as a wrong voltage. Walsum 10
belongs to Walsum, not Schwelgern; Bexbach belongs to Mittelbexbach, not St-Barbara;
Trianel Hamm belongs to Geithe, not Gersteinwerk; Datteln 4 has its own terminal,
not Kusenhorst. These are connection corrections, not changes to branch limits.
Existing offshore farm-to-landing assignments are retained, including the
documented Global Tech I / BorWin3 assumption in `offshore_connections.csv`.

Population and sector-demand placement follow the base branch's equal split over
connected voltage levels; reviewed plant terminals do not alter that allocation.
The base branch's corrected Neurath substation assignments are retained. There is
no size-based fallback, additional Neurath exception, transformer-rating change
or margin change.
Within each technology, allocation conserves the supplied substation capacity
total, including its 0.001 MW rounding precision.

Regenerate the backcast inputs with:

```sh
.venv/bin/python scripts/build_desub_shares.py --network NETWORK_DIR --out SHARES_DIR
```

Configure with `--plant-connections PATH`. A CSV containing just
`plant_id,zone_id` as its header restores the original plant placement. Custom
plant inventories and original placements are accepted through `--plants` and
`--plant-placements`. Unknown plants/buses, disconnected targets, duplicate
overrides and transfers exceeding original capacity are errors. A different
inventory needs a matching reviewed table (or an empty one), not silent omissions.

MaStR connection evidence is from the public 1 October 2026 XML export
(`Lokationen_*.xml`, `Netzanschlusspunkte_*.xml`, `Katalogwerte.xml`),
[Bundesnetzagentur](https://www.marktstammdatenregister.de/MaStR/Datendownload),
licensed [DL-DE-BY-2.0](https://www.govdata.de/dl-de/by-2-0). It is a current
register snapshot, not proof that every connection was unchanged during 2023.
The cited commissioning/project/plant documentation provides the historic
cross-check where available. Secondary sources are identified by their URLs;
their exact voltage claims are not misrepresented as MaStR observations.
