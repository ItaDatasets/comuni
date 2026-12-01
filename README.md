# Comuni

Dataset of Italian municipalities (`v2026.12.0`), covering **7,894 active municipalities** (as of 2026-12-01) and **9,601 historical municipal codes** (1948–2026).

## FILES

<table>
  <thead>
    <tr>
      <th>DATASET</th>
      <th>TIER</th>
      <th>FORMAT</th>
      <th>FILE</th>
      <th>SIZE</th>
      <th>ROWS</th>
      <th>COLUMNS</th>
      <th>SCOPE</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td rowspan="2"><code>comuni</code></td>
      <td rowspan="2"><code>processed</code></td>
      <td>Parquet</td>
      <td><a href="data/comuni.parquet"><code>data/comuni.parquet</code></a></td>
      <td>1.91 MB</td>
      <td rowspan="2">7,894</td>
      <td rowspan="2">80</td>
      <td rowspan="2">Active municipalities (official PA sources only)</td>
    </tr>
    <tr>
      <td>CSV</td>
      <td><a href="data/comuni.csv"><code>data/comuni.csv</code></a></td>
      <td>4.77 MB</td>
    </tr>
    <tr>
      <td rowspan="2"><code>comuni_enriched</code></td>
      <td rowspan="2"><code>enriched</code></td>
      <td>Parquet</td>
      <td><a href="data/comuni_enriched.parquet"><code>data/comuni_enriched.parquet</code></a></td>
      <td>2.08 MB</td>
      <td rowspan="2">7,894</td>
      <td rowspan="2">86</td>
      <td rowspan="2">Active municipalities + Wikidata, Wikipedia, and Wikimedia identifiers</td>
    </tr>
    <tr>
      <td>CSV</td>
      <td><a href="data/comuni_enriched.csv"><code>data/comuni_enriched.csv</code></a></td>
      <td>5.13 MB</td>
    </tr>
    <tr>
      <td><code>comuni_history</code></td>
      <td><code>processed</code></td>
      <td>Parquet</td>
      <td><a href="data/comuni_history.parquet"><code>data/comuni_history.parquet</code></a></td>
      <td>2.05 MB</td>
      <td>9,601</td>
      <td>80</td>
      <td>1948–2026 active + dissolved/renumbered codes (official PA sources only)</td>
    </tr>
    <tr>
      <td><code>comuni_history_enriched</code></td>
      <td><code>enriched</code></td>
      <td>Parquet</td>
      <td><a href="data/comuni_history_enriched.parquet"><code>data/comuni_history_enriched.parquet</code></a></td>
      <td>2.26 MB</td>
      <td>9,601</td>
      <td>86</td>
      <td>1948–2026 active + dissolved/renumbered codes + enriched identifiers and fallbacks</td>
    </tr>
  </tbody>
</table>

`comuni_history*` is provided for longitudinal joins with historical datasets (e.g., pre-2026 Sardinia province codes, historical municipal budgets, or historical elections) via `absorbing_municipality_id`, `suppression_reason`, and `year_suppressed`. For current cross-sectional analysis, use `data/comuni.parquet` or `data/comuni.csv`.

## USAGE

```python
import pandas as pd

df = pd.read_parquet("data/comuni.parquet")
```

```sql
-- DuckDB
SELECT province_plate_number, COUNT(*) AS municipalities, SUM(resident_population) AS pop_2026
FROM 'data/comuni.parquet'
GROUP BY 1
ORDER BY pop_2026 DESC
LIMIT 10;
```

Verify checksums and run dataset validation tests:

```bash
shasum -a 256 -c SHA256SUMS.txt
python3 -m unittest discover -s tests -v
```

## CANONICAL IDENTIFIERS

In `enriched` files, `website` is the only full URL column. External references store stable identifiers:

<table>
  <thead>
    <tr>
      <th>FIELD</th>
      <th>PROJECT / SITE</th>
      <th>FORMAT</th>
      <th>FORMATTER URL</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>wikidata_id</code></td>
      <td>Wikidata</td>
      <td><code>Q\d+</code></td>
      <td><code>https://www.wikidata.org/wiki/$1</code></td>
    </tr>
    <tr>
      <td><code>wikipedia_it_pageid</code></td>
      <td>Italian Wikipedia</td>
      <td>Integer <code>curid</code></td>
      <td><code>https://it.wikipedia.org/?curid=$1</code></td>
    </tr>
    <tr>
      <td rowspan="2"><code>coat_of_arms_pageid</code> + <code>coat_of_arms_wiki_site</code></td>
      <td><code>commons</code></td>
      <td rowspan="2">Integer File <code>curid</code></td>
      <td><code>https://commons.wikimedia.org/?curid=$1</code></td>
    </tr>
    <tr>
      <td><code>itwiki</code></td>
      <td><code>https://it.wikipedia.org/?curid=$1</code></td>
    </tr>
  </tbody>
</table>

## SCHEMA & PROVENANCE

Machine-readable metadata is available in [`datapackage.json`](datapackage.json) and [`metadata.json`](metadata.json).
The `DATA REFERENCE DATE` column reports the reference date or period of the underlying upstream data.

<details>
<summary><strong>1. OFFICIAL PA FIELDS (PROCESSED, 80 COLUMNS)</strong></summary>

<table>
  <thead>
    <tr>
      <th>COLUMN</th>
      <th>TYPE</th>
      <th>ACTIVE COVERAGE</th>
      <th>DATA REFERENCE DATE</th>
      <th>DESCRIPTION</th>
      <th>SOURCE</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>municipality_id</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>1948–2026 (as of 2026-12-01)</td>
      <td>6-digit ISTAT municipality code (primary key)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=61&amp;pdata=01/12/2026">reportspooljson?pfun=61&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>municipality_cadastral_code</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>1948–2026 (as of 2026-12-01)</td>
      <td>4-character Belfiore cadastral code</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=61&amp;pdata=01/12/2026">reportspooljson?pfun=61&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>tax_code</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>1948–2026 (as of 2026-12-01)</td>
      <td>11-digit municipal tax code (Codice Fiscale)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=61&amp;pdata=01/12/2026">reportspooljson?pfun=61&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>ipa_code</code></td>
      <td><code>string</code></td>
      <td>7,893/7,894</td>
      <td>2026-05-25</td>
      <td>AgID IPA entity code (e.g., c_g702)</td>
      <td><a href="https://indicepa.gov.it/ipa-dati/dataset/enti/resource/d09adf99-dc10-4349-8c53-27b1e5aa97b6">enti.xlsx</a> (AgID)</td>
    </tr>
    <tr>
      <td><code>municipality_name</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>1948–2026 (as of 2026-12-01)</td>
      <td>Official Italian municipality name</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=61&amp;pdata=01/12/2026">reportspooljson?pfun=61&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>municipality_name_full</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>1948–2026 (as of 2026-12-01)</td>
      <td>Official full name including bilingual form</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=61&amp;pdata=01/12/2026">reportspooljson?pfun=61&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>municipality_name_alt</code></td>
      <td><code>string</code></td>
      <td>124/7,894</td>
      <td>1948–2026 (as of 2026-12-01)</td>
      <td>Official name in the co-official secondary language</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=61&amp;pdata=01/12/2026">reportspooljson?pfun=61&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>is_active</code></td>
      <td><code>bool</code></td>
      <td>7,894/7,894</td>
      <td>1948–2026 (as of 2026-12-01)</td>
      <td>True if active on 2026-12-01; False if dissolved, merged, or renumbered</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=61&amp;pdata=01/12/2026">reportspooljson?pfun=61&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>first_seen_year</code></td>
      <td><code>Int16</code></td>
      <td>7,894/7,894</td>
      <td>1948–2026 (as of 2026-12-01)</td>
      <td>First year present in annual SITUAS snapshots (from 1948)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=61&amp;pdata=01/12/2026">reportspooljson?pfun=61&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>last_seen_year</code></td>
      <td><code>Int16</code></td>
      <td>7,894/7,894</td>
      <td>1948–2026 (as of 2026-12-01)</td>
      <td>Last year present in annual SITUAS snapshots (up to 2026)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=61&amp;pdata=01/12/2026">reportspooljson?pfun=61&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>year_suppressed</code></td>
      <td><code>Int16</code></td>
      <td>0/7,894</td>
      <td>1948–2026 (through 2026-05-14)</td>
      <td>Year the code ceased to be active (null if active)</td>
      <td><a href="https://situas.istat.it/">reportspooljson?pfun=62</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>suppression_reason</code></td>
      <td><code>string</code></td>
      <td>0/7,894</td>
      <td>1948–2026 (through 2026-05-14)</td>
      <td>ISTAT variation type (e.g., ES-Estinzione, RN-Rinumerazione)</td>
      <td><a href="https://situas.istat.it/">reportspooljson?pfun=62</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>absorbing_municipality_id</code></td>
      <td><code>string</code></td>
      <td>0/7,894</td>
      <td>1948–2026 (through 2026-05-14)</td>
      <td>6-digit ISTAT code of the successor/absorbing municipality</td>
      <td><a href="https://situas.istat.it/">reportspooljson?pfun=62</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>absorbing_municipality_name</code></td>
      <td><code>string</code></td>
      <td>0/7,894</td>
      <td>1948–2026 (through 2026-05-14)</td>
      <td>Name of the successor/absorbing municipality</td>
      <td><a href="https://situas.istat.it/">reportspooljson?pfun=62</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>region_id</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>1948–2026 (as of 2026-12-01)</td>
      <td>2-digit ISTAT region code (01–20)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=61&amp;pdata=01/12/2026">reportspooljson?pfun=61&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>region_name</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>1948–2026 (as of 2026-12-01)</td>
      <td>Official ISTAT region name</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=61&amp;pdata=01/12/2026">reportspooljson?pfun=61&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>macro_region_code</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2026-02-26</td>
      <td>ISTAT geographical macro-region code (1–5)</td>
      <td><a href="https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.xlsx">Elenco-comuni-italiani.xlsx</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>macro_region</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2026-02-26</td>
      <td>ISTAT geographical macro-region name</td>
      <td><a href="https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.xlsx">Elenco-comuni-italiani.xlsx</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>uts_code</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>1948–2026 (as of 2026-12-01)</td>
      <td>3-digit ISTAT supra-municipal territorial unit code (UTS)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=61&amp;pdata=01/12/2026">reportspooljson?pfun=61&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>province_id</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2026-02-26</td>
      <td>3-digit historical ISTAT province code</td>
      <td><a href="https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.xlsx">Elenco-comuni-italiani.xlsx</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>province_name</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2026-02-26</td>
      <td>Province, metropolitan city, or free municipal consortium name</td>
      <td><a href="https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.xlsx">Elenco-comuni-italiani.xlsx</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>province_plate_number</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>1948–2026 (as of 2026-12-01)</td>
      <td>Provincial vehicle plate code (e.g., PI, MI, RM)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=61&amp;pdata=01/12/2026">reportspooljson?pfun=61&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>is_provincial_capital</code></td>
      <td><code>bool</code></td>
      <td>7,894/7,894</td>
      <td>2026-02-26</td>
      <td>True if provincial or metropolitan capital</td>
      <td><a href="https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.xlsx">Elenco-comuni-italiani.xlsx</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>nuts1_code</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2026-02-26</td>
      <td>Eurostat NUTS-1 (2024) code</td>
      <td><a href="https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.xlsx">Elenco-comuni-italiani.xlsx</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>nuts2_code</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2026-02-26</td>
      <td>Eurostat NUTS-2 (2024) code</td>
      <td><a href="https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.xlsx">Elenco-comuni-italiani.xlsx</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>nuts3_code</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2026-02-26</td>
      <td>Eurostat NUTS-3 (2024) code</td>
      <td><a href="https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.xlsx">Elenco-comuni-italiani.xlsx</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>longitude</code></td>
      <td><code>Float64</code></td>
      <td>7,894/7,894</td>
      <td>2026-01-01</td>
      <td>WGS84 polygon centroid longitude</td>
      <td><a href="https://www.istat.it/notizia/confini-delle-unita-amministrative-a-fini-statistici-al-1-gennaio-2018-2/">Com01012026_WGS84.shp</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>latitude</code></td>
      <td><code>Float64</code></td>
      <td>7,894/7,894</td>
      <td>2026-01-01</td>
      <td>WGS84 polygon centroid latitude</td>
      <td><a href="https://www.istat.it/notizia/confini-delle-unita-amministrative-a-fini-statistici-al-1-gennaio-2018-2/">Com01012026_WGS84.shp</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>bbox_min_lon</code></td>
      <td><code>float64</code></td>
      <td>7,894/7,894</td>
      <td>2026-01-01</td>
      <td>Minimum WGS84 longitude of bounding box (West)</td>
      <td><a href="https://www.istat.it/notizia/confini-delle-unita-amministrative-a-fini-statistici-al-1-gennaio-2018-2/">Com01012026_WGS84.shp</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>bbox_min_lat</code></td>
      <td><code>float64</code></td>
      <td>7,894/7,894</td>
      <td>2026-01-01</td>
      <td>Minimum WGS84 latitude of bounding box (South)</td>
      <td><a href="https://www.istat.it/notizia/confini-delle-unita-amministrative-a-fini-statistici-al-1-gennaio-2018-2/">Com01012026_WGS84.shp</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>bbox_max_lon</code></td>
      <td><code>float64</code></td>
      <td>7,894/7,894</td>
      <td>2026-01-01</td>
      <td>Maximum WGS84 longitude of bounding box (East)</td>
      <td><a href="https://www.istat.it/notizia/confini-delle-unita-amministrative-a-fini-statistici-al-1-gennaio-2018-2/">Com01012026_WGS84.shp</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>bbox_max_lat</code></td>
      <td><code>float64</code></td>
      <td>7,894/7,894</td>
      <td>2026-01-01</td>
      <td>Maximum WGS84 latitude of bounding box (North)</td>
      <td><a href="https://www.istat.it/notizia/confini-delle-unita-amministrative-a-fini-statistici-al-1-gennaio-2018-2/">Com01012026_WGS84.shp</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>degurba_code</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2026-12-01</td>
      <td>Eurostat DEGURBA code (1=Cities, 2=Towns/suburbs, 3=Rural)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=73&amp;pdata=01/12/2026">reportspooljson?pfun=73&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>degurba_label</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2026-12-01</td>
      <td>Eurostat DEGURBA classification label</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=73&amp;pdata=01/12/2026">reportspooljson?pfun=73&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>altimetric_zone_code</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2026-12-01</td>
      <td>ISTAT altimetric zone code (1–5)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=73&amp;pdata=01/12/2026">reportspooljson?pfun=73&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>altitude_m</code></td>
      <td><code>Int64</code></td>
      <td>7,894/7,894</td>
      <td>2026-12-01</td>
      <td>Elevation of the municipal center (meters a.s.l.)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=73&amp;pdata=01/12/2026">reportspooljson?pfun=73&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>is_coastal</code></td>
      <td><code>object</code></td>
      <td>7,894/7,894</td>
      <td>2026-12-01</td>
      <td>True if coastal municipality (COM_LIT=1)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=73&amp;pdata=01/12/2026">reportspooljson?pfun=73&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>is_island</code></td>
      <td><code>object</code></td>
      <td>7,894/7,894</td>
      <td>2026-12-01</td>
      <td>True if island municipality (COM_ISO=1)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=73&amp;pdata=01/12/2026">reportspooljson?pfun=73&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>coastal_zone_code</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2026-12-01</td>
      <td>Eurostat/ISTAT coastal zone code</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=73&amp;pdata=01/12/2026">reportspooljson?pfun=73&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>snai_code</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2020 (SNAI)</td>
      <td>SNAI 2020 Inner Areas class (A–F)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=75&amp;pdata=01/12/2026">reportspooljson?pfun=75&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>snai_label</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2020 (SNAI)</td>
      <td>SNAI 2020 Inner Areas class description</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=75&amp;pdata=01/12/2026">reportspooljson?pfun=75&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>is_internal_area</code></td>
      <td><code>object</code></td>
      <td>7,894/7,894</td>
      <td>2020 (SNAI)</td>
      <td>True if classified as SNAI Inner Area (classes D, E, F)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=75&amp;pdata=01/12/2026">reportspooljson?pfun=75&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>is_mountain_municipality</code></td>
      <td><code>object</code></td>
      <td>7,894/7,894</td>
      <td>2014 (Mountain Zones)</td>
      <td>True if classified as mountain municipality (ZONE_MONTANE_2014=1)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=75&amp;pdata=01/12/2026">reportspooljson?pfun=75&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>seismic_zone</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2025-05</td>
      <td>Official DPC seismic risk zone (1–4)</td>
      <td><a href="https://rischi.protezionecivile.gov.it/it/sismico/attivita/classificazione-sismica/">classificazione-sismica-aggiornata-maggio-2025.csv</a> (Dipartimento della Protezione Civile)</td>
    </tr>
    <tr>
      <td><code>area_km2</code></td>
      <td><code>Float64</code></td>
      <td>7,894/7,894</td>
      <td>2026-12-01</td>
      <td>Municipal surface area (km²)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=74&amp;pdata=01/12/2026">reportspooljson?pfun=74&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>legal_population</code></td>
      <td><code>Int64</code></td>
      <td>7,894/7,894</td>
      <td>2021 (Permanent Census)</td>
      <td>Legal population from latest Permanent Census</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=74&amp;pdata=01/12/2026">reportspooljson?pfun=74&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>census_year</code></td>
      <td><code>Int16</code></td>
      <td>7,894/7,894</td>
      <td>2021 (Permanent Census)</td>
      <td>Census reference year (2021)</td>
      <td><a href="https://situas-servizi.istat.it/publish/reportspooljson?pfun=74&amp;pdata=01/12/2026">reportspooljson?pfun=74&amp;pdata=01/12/2026</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>resident_population</code></td>
      <td><code>Int64</code></td>
      <td>7,894/7,894</td>
      <td>2026-01-01</td>
      <td>Resident population as of January 1, 2026</td>
      <td><a href="https://demo.istat.it/data/posas/POSAS_2026_it_Comuni.zip">POSAS_2026_it_Comuni.csv</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>population_year</code></td>
      <td><code>Int16</code></td>
      <td>7,894/7,894</td>
      <td>2026-01-01</td>
      <td>Reference year of resident_population (2026)</td>
      <td><a href="https://demo.istat.it/data/posas/POSAS_2026_it_Comuni.zip">POSAS_2026_it_Comuni.csv</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>population_density_km2</code></td>
      <td><code>Float64</code></td>
      <td>7,894/7,894</td>
      <td>2026-01-01</td>
      <td>Population density (2026 residents per km²)</td>
      <td><a href="https://demo.istat.it/data/posas/POSAS_2026_it_Comuni.zip">POSAS_2026_it_Comuni.csv</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>mean_age</code></td>
      <td><code>Float64</code></td>
      <td>7,894/7,894</td>
      <td>2026-01-01</td>
      <td>Mean age of resident population on 2026-01-01 (years)</td>
      <td><a href="https://demo.istat.it/data/posas/POSAS_2026_it_Comuni.zip">POSAS_2026_it_Comuni.csv</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>aging_index</code></td>
      <td><code>Float64</code></td>
      <td>7,891/7,894</td>
      <td>2026-01-01</td>
      <td>Aging index on 2026-01-01 (65+ per 100 residents aged 0–14)</td>
      <td><a href="https://demo.istat.it/data/posas/POSAS_2026_it_Comuni.zip">POSAS_2026_it_Comuni.csv</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>foreign_residents</code></td>
      <td><code>Int64</code></td>
      <td>7,894/7,894</td>
      <td>2026-01-01</td>
      <td>Foreign resident population on 2026-01-01</td>
      <td><a href="https://demo.istat.it/data/strasa/STRASA_2026_it_Comuni.zip">STRASA_2026_it_Comuni.csv</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>foreign_residents_pct</code></td>
      <td><code>Float64</code></td>
      <td>7,894/7,894</td>
      <td>2026-01-01</td>
      <td>Foreign residents share of 2026 resident population (%)</td>
      <td><a href="https://demo.istat.it/data/strasa/STRASA_2026_it_Comuni.zip">STRASA_2026_it_Comuni.csv</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>irpef_year</code></td>
      <td><code>Int16</code></td>
      <td>7,893/7,894</td>
      <td>2024 (Tax Year 2023)</td>
      <td>IRPEF release year (2024 filings, 2023 tax year)</td>
      <td><a href="https://www1.finanze.gov.it/finanze/analisi_stat/public/v_4_0_0/contenuti/Redditi_e_principali_variabili_IRPEF_su_base_comunale_CSV_2024.zip">Redditi_e_principali_variabili_IRPEF_su_base_comunale_CSV_2024.csv</a> (MEF — Dipartimento delle Finanze)</td>
    </tr>
    <tr>
      <td><code>irpef_taxpayers</code></td>
      <td><code>Int64</code></td>
      <td>7,893/7,894</td>
      <td>2024 (Tax Year 2023)</td>
      <td>Number of IRPEF taxpayers</td>
      <td><a href="https://www1.finanze.gov.it/finanze/analisi_stat/public/v_4_0_0/contenuti/Redditi_e_principali_variabili_IRPEF_su_base_comunale_CSV_2024.zip">Redditi_e_principali_variabili_IRPEF_su_base_comunale_CSV_2024.csv</a> (MEF — Dipartimento delle Finanze)</td>
    </tr>
    <tr>
      <td><code>irpef_taxable_income_eur</code></td>
      <td><code>Int64</code></td>
      <td>7,893/7,894</td>
      <td>2024 (Tax Year 2023)</td>
      <td>Total declared IRPEF taxable income (EUR)</td>
      <td><a href="https://www1.finanze.gov.it/finanze/analisi_stat/public/v_4_0_0/contenuti/Redditi_e_principali_variabili_IRPEF_su_base_comunale_CSV_2024.zip">Redditi_e_principali_variabili_IRPEF_su_base_comunale_CSV_2024.csv</a> (MEF — Dipartimento delle Finanze)</td>
    </tr>
    <tr>
      <td><code>irpef_avg_income_eur</code></td>
      <td><code>Float64</code></td>
      <td>7,893/7,894</td>
      <td>2024 (Tax Year 2023)</td>
      <td>Mean IRPEF taxable income per taxpayer (EUR)</td>
      <td><a href="https://www1.finanze.gov.it/finanze/analisi_stat/public/v_4_0_0/contenuti/Redditi_e_principali_variabili_IRPEF_su_base_comunale_CSV_2024.zip">Redditi_e_principali_variabili_IRPEF_su_base_comunale_CSV_2024.csv</a> (MEF — Dipartimento delle Finanze)</td>
    </tr>
    <tr>
      <td><code>schools_count</code></td>
      <td><code>Int32</code></td>
      <td>7,894/7,894</td>
      <td>2025/2026 (2025-09-01)</td>
      <td>Active public and private schools (all levels)</td>
      <td><a href="https://dati.istruzione.it/opendata/opendata/catalogo/elements1/leaf/?datasetId=DS0400SCUANAGRAFESTAT">SCUANAGRAFESTAT20252620250901.csv</a>, <a href="https://dati.istruzione.it/opendata/opendata/catalogo/elements1/leaf/?datasetId=DS0410SCUANAGRAFEPAR">SCUANAGRAFEPAR20252620250901.csv</a> (Ministero dell&#x27;Istruzione e del Merito)</td>
    </tr>
    <tr>
      <td><code>high_schools_count</code></td>
      <td><code>Int32</code></td>
      <td>7,894/7,894</td>
      <td>2025/2026 (2025-09-01)</td>
      <td>Active upper secondary schools</td>
      <td><a href="https://dati.istruzione.it/opendata/opendata/catalogo/elements1/leaf/?datasetId=DS0400SCUANAGRAFESTAT">SCUANAGRAFESTAT20252620250901.csv</a>, <a href="https://dati.istruzione.it/opendata/opendata/catalogo/elements1/leaf/?datasetId=DS0410SCUANAGRAFEPAR">SCUANAGRAFEPAR20252620250901.csv</a> (Ministero dell&#x27;Istruzione e del Merito)</td>
    </tr>
    <tr>
      <td><code>pharmacies_count</code></td>
      <td><code>Int32</code></td>
      <td>7,894/7,894</td>
      <td>2026-06-05</td>
      <td>Active pharmacies (validity open)</td>
      <td><a href="https://www.dati.salute.gov.it/it/dataset/farmacie/">FRM_FARMA_5_20260605.csv</a> (Ministero della Salute)</td>
    </tr>
    <tr>
      <td><code>parapharmacies_count</code></td>
      <td><code>Int32</code></td>
      <td>7,894/7,894</td>
      <td>2026-06-05</td>
      <td>Active parapharmacies (validity open)</td>
      <td><a href="https://www.dati.salute.gov.it/it/dataset/parafarmacie/">FRM_PFARMA_7_20260605.csv</a> (Ministero della Salute)</td>
    </tr>
    <tr>
      <td><code>libraries_count</code></td>
      <td><code>Int32</code></td>
      <td>7,894/7,894</td>
      <td>2026-05-23</td>
      <td>Libraries in the National Library Registry (ICCU)</td>
      <td><a href="https://opendata.anagrafe.iccu.sbn.it/opendata.zip">biblioteche.json (opendata.zip)</a> (MiC — ICCU)</td>
    </tr>
    <tr>
      <td><code>road_accidents_2024</code></td>
      <td><code>Int32</code></td>
      <td>7,894/7,894</td>
      <td>2024</td>
      <td>Road traffic accidents with injuries (2024)</td>
      <td><a href="https://www.istat.it/microdati/rilevazione-degli-incidenti-stradali-con-lesioni-alle-persone/">INCSTRAD_Microdati_2024.txt</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>road_accidents_injured_2024</code></td>
      <td><code>Int32</code></td>
      <td>7,894/7,894</td>
      <td>2024</td>
      <td>Injured persons in road traffic accidents (2024)</td>
      <td><a href="https://www.istat.it/microdati/rilevazione-degli-incidenti-stradali-con-lesioni-alle-persone/">INCSTRAD_Microdati_2024.txt</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>road_accidents_deaths_2024</code></td>
      <td><code>Int32</code></td>
      <td>7,894/7,894</td>
      <td>2024</td>
      <td>Fatalities within 30 days in road traffic accidents (2024)</td>
      <td><a href="https://www.istat.it/microdati/rilevazione-degli-incidenti-stradali-con-lesioni-alle-persone/">INCSTRAD_Microdati_2024.txt</a> (ISTAT)</td>
    </tr>
    <tr>
      <td><code>streets_count</code></td>
      <td><code>Int32</code></td>
      <td>7,891/7,894</td>
      <td>2026-05-04</td>
      <td>Distinct official street names (odonimi)</td>
      <td><a href="https://www.anncsu.gov.it/">INDIR_ITA_20260504.csv</a> (Agenzia delle Entrate &amp; ISTAT)</td>
    </tr>
    <tr>
      <td><code>addresses_count</code></td>
      <td><code>Int32</code></td>
      <td>7,891/7,894</td>
      <td>2026-05-04</td>
      <td>Total geocoded civic house numbers</td>
      <td><a href="https://www.anncsu.gov.it/">INDIR_ITA_20260504.csv</a> (Agenzia delle Entrate &amp; ISTAT)</td>
    </tr>
    <tr>
      <td><code>postal_code</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2026-05-25</td>
      <td>5-digit postal code (CAP)</td>
      <td><a href="https://indicepa.gov.it/ipa-dati/dataset/enti/resource/d09adf99-dc10-4349-8c53-27b1e5aa97b6">enti.xlsx</a> (AgID)</td>
    </tr>
    <tr>
      <td><code>website</code></td>
      <td><code>string</code></td>
      <td>7,893/7,894</td>
      <td>2026-05-25</td>
      <td>Official institutional HTTPS website URL</td>
      <td><a href="https://indicepa.gov.it/ipa-dati/dataset/enti/resource/d09adf99-dc10-4349-8c53-27b1e5aa97b6">enti.xlsx</a> (AgID)</td>
    </tr>
    <tr>
      <td><code>pec</code></td>
      <td><code>string</code></td>
      <td>7,893/7,894</td>
      <td>2026-05-25</td>
      <td>Official Certified Electronic Mail (PEC) address</td>
      <td><a href="https://indicepa.gov.it/ipa-dati/dataset/enti/resource/d09adf99-dc10-4349-8c53-27b1e5aa97b6">enti.xlsx</a> (AgID)</td>
    </tr>
    <tr>
      <td><code>mayor_first_name</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2026-08-24</td>
      <td>Incumbent Mayor or Commissioner first name</td>
      <td><a href="https://dait.interno.gov.it/documenti/ammcom.csv">ammcom.csv</a> (Ministero dell&#x27;Interno — DAIT)</td>
    </tr>
    <tr>
      <td><code>mayor_last_name</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2026-08-24</td>
      <td>Incumbent Mayor or Commissioner last name</td>
      <td><a href="https://dait.interno.gov.it/documenti/ammcom.csv">ammcom.csv</a> (Ministero dell&#x27;Interno — DAIT)</td>
    </tr>
    <tr>
      <td><code>mayor_gender</code></td>
      <td><code>string</code></td>
      <td>7,805/7,894</td>
      <td>2026-08-24</td>
      <td>Incumbent Mayor or Commissioner gender (M/F)</td>
      <td><a href="https://dait.interno.gov.it/documenti/ammcom.csv">ammcom.csv</a> (Ministero dell&#x27;Interno — DAIT)</td>
    </tr>
    <tr>
      <td><code>mayor_birth_date</code></td>
      <td><code>string</code></td>
      <td>7,805/7,894</td>
      <td>2026-08-24</td>
      <td>Incumbent Mayor or Commissioner birth date (YYYY-MM-DD)</td>
      <td><a href="https://dait.interno.gov.it/documenti/ammcom.csv">ammcom.csv</a> (Ministero dell&#x27;Interno — DAIT)</td>
    </tr>
    <tr>
      <td><code>mayor_election_date</code></td>
      <td><code>string</code></td>
      <td>7,884/7,894</td>
      <td>2026-08-24</td>
      <td>Election or appointment date (YYYY-MM-DD)</td>
      <td><a href="https://dait.interno.gov.it/documenti/ammcom.csv">ammcom.csv</a> (Ministero dell&#x27;Interno — DAIT)</td>
    </tr>
    <tr>
      <td><code>mayor_party</code></td>
      <td><code>string</code></td>
      <td>7,381/7,894</td>
      <td>2026-08-24</td>
      <td>Supporting electoral list, party, or coalition</td>
      <td><a href="https://dait.interno.gov.it/documenti/ammcom.csv">ammcom.csv</a> (Ministero dell&#x27;Interno — DAIT)</td>
    </tr>
    <tr>
      <td><code>mayor_role</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2026-08-24</td>
      <td>Office title (Sindaco, Commissario Straordinario, etc.)</td>
      <td><a href="https://dait.interno.gov.it/documenti/ammcom.csv">ammcom.csv</a> (Ministero dell&#x27;Interno — DAIT)</td>
    </tr>
    <tr>
      <td><code>mayor_education_level</code></td>
      <td><code>string</code></td>
      <td>7,086/7,894</td>
      <td>2026-08-24</td>
      <td>Declared educational attainment</td>
      <td><a href="https://dait.interno.gov.it/documenti/ammcom.csv">ammcom.csv</a> (Ministero dell&#x27;Interno — DAIT)</td>
    </tr>
    <tr>
      <td><code>mayor_profession</code></td>
      <td><code>string</code></td>
      <td>6,595/7,894</td>
      <td>2026-08-24</td>
      <td>Declared profession</td>
      <td><a href="https://dait.interno.gov.it/documenti/ammcom.csv">ammcom.csv</a> (Ministero dell&#x27;Interno — DAIT)</td>
    </tr>
  </tbody>
</table>

</details>

<details>
<summary><strong>2. ADDITIONAL FIELDS (ENRICHED, 6 COLUMNS)</strong></summary>

<table>
  <thead>
    <tr>
      <th>COLUMN</th>
      <th>TYPE</th>
      <th>ACTIVE COVERAGE</th>
      <th>DATA REFERENCE DATE</th>
      <th>DESCRIPTION</th>
      <th>SOURCE</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>wikidata_id</code></td>
      <td><code>string</code></td>
      <td>7,894/7,894</td>
      <td>2026-12-01</td>
      <td>Wikidata QID (https://www.wikidata.org/wiki/$1)</td>
      <td><a href="https://query.wikidata.org/">sparql</a> (Wikimedia Foundation)</td>
    </tr>
    <tr>
      <td><code>wikipedia_it_pageid</code></td>
      <td><code>Int64</code></td>
      <td>7,894/7,894</td>
      <td>2026-12-01</td>
      <td>Italian Wikipedia curid (https://it.wikipedia.org/?curid=$1)</td>
      <td><a href="https://it.wikipedia.org/w/api.php">w/api.php</a> (Wikimedia Foundation)</td>
    </tr>
    <tr>
      <td><code>coat_of_arms_pageid</code></td>
      <td><code>Int64</code></td>
      <td>7,871/7,894</td>
      <td>2026-12-01</td>
      <td>Wikimedia MediaWiki File curid for coat of arms</td>
      <td><a href="https://commons.wikimedia.org/w/api.php">w/api.php</a> (Wikimedia Foundation)</td>
    </tr>
    <tr>
      <td><code>coat_of_arms_wiki_site</code></td>
      <td><code>string</code></td>
      <td>7,871/7,894</td>
      <td>2026-12-01</td>
      <td>Wikimedia site for coat_of_arms_pageid (commons | itwiki)</td>
      <td><a href="https://commons.wikimedia.org/w/api.php">w/api.php</a> (Wikimedia Foundation)</td>
    </tr>
    <tr>
      <td><code>phone_prefix</code></td>
      <td><code>string</code></td>
      <td>7,883/7,894</td>
      <td>2026-12-01</td>
      <td>Local landline dialing prefix (e.g., 050)</td>
      <td><a href="https://query.wikidata.org/">sparql</a> (Wikimedia Foundation)</td>
    </tr>
    <tr>
      <td><code>patron_saint</code></td>
      <td><code>string</code></td>
      <td>6,092/7,894</td>
      <td>2026-12-01</td>
      <td>Patron saint of the municipality (Italian label)</td>
      <td><a href="https://query.wikidata.org/">sparql</a> (Wikimedia Foundation)</td>
    </tr>
  </tbody>
</table>

</details>

<details>
<summary><strong>3. FALLBACK COVERAGE (HISTORY & DISSOLVED MUNICIPALITIES, 4 COLUMNS)</strong></summary>

Fallback values applied to official columns only when missing in PA registries (chiefly dissolved historical codes in `comuni_history_enriched.parquet`):

<table>
  <thead>
    <tr>
      <th>COLUMN</th>
      <th>TYPE</th>
      <th>HISTORY COVERAGE (ENRICHED VS OFFICIAL PA)</th>
      <th>DATA REFERENCE DATE</th>
      <th>FALLBACK SOURCE</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>longitude</code></td>
      <td><code>Float64</code></td>
      <td>9,541/9,601 (vs 7,897/9,601)</td>
      <td>2026-12-01</td>
      <td><a href="https://query.wikidata.org/">sparql</a> (Wikimedia Foundation)</td>
    </tr>
    <tr>
      <td><code>latitude</code></td>
      <td><code>Float64</code></td>
      <td>9,541/9,601 (vs 7,897/9,601)</td>
      <td>2026-12-01</td>
      <td><a href="https://query.wikidata.org/">sparql</a> (Wikimedia Foundation)</td>
    </tr>
    <tr>
      <td><code>postal_code</code></td>
      <td><code>string</code></td>
      <td>9,532/9,601 (vs 9,174/9,601)</td>
      <td>2026-12-01</td>
      <td><a href="https://query.wikidata.org/">sparql</a> (Wikimedia Foundation)</td>
    </tr>
    <tr>
      <td><code>website</code></td>
      <td><code>string</code></td>
      <td>9,335/9,601 (vs 9,151/9,601)</td>
      <td>2026-12-01</td>
      <td><a href="https://query.wikidata.org/">sparql</a> (Wikimedia Foundation)</td>
    </tr>
  </tbody>
</table>

</details>

## CITATION

Metadata follows [CFF 1.2.0](CITATION.cff):

```bibtex
@dataset{malay_2026_comuni,
  author    = {Malay, Lyubomyr},
  title     = {Comuni},
  year      = {2026},
  version   = {2026.12.0},
  url       = {https://github.com/itadatasets/comuni},
  license   = {CC-BY-4.0}
}
```

## LICENSE

- Official PA data (`comuni.parquet`, `comuni.csv`, `comuni_history.parquet`): **CC-BY 4.0** / **CC0 1.0** / **IODL 2.0** (per-source licenses in [`metadata.json`](metadata.json)).
- Enriched fields (`comuni_enriched.parquet`, `comuni_enriched.csv`, `comuni_history_enriched.parquet`): **CC0 1.0** (Wikidata) and **CC-BY-SA 4.0 / Public Domain** (Wikipedia / Wikimedia Commons).
- Code and tests: **MIT License** ([`LICENSE`](LICENSE)).
