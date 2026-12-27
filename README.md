# Export diversification and sampling in HS92

**How much does measured export concentration change when we sample 2,500 products per economy and year?**

This repository uses observed HS 1992 merchandise trade for 20 economies from 2013 through 2022. All inputs needed for the calculations are included. The research snapshot contains two disjoint partitions of the eligible basket, a wider export reference and a coverage audit.

## Reproduce

Use Python 3.12. Place the four CSV files together in data/ or beside the scripts. Run from the repository root.

```bash
python -m pip install -r requirements-hs92.txt
python trade_analysis.py
python trade_benchmark.py
```

The benchmark is optional and uses the resource module on Linux or macOS. Both scripts can also run directly in VS Code. No internet access is needed after package installation. Output files go to results/. The implementation and documentation were prepared with AI assistance.

## Input snapshot

| File | Rows | Purpose |
|---|---:|---|
| hs92_sample_500k.csv | 500,000 | 2,500 products per country-year, selected using pandas with seed 690 |
| hs92_remainder.csv | 489,780 | Remaining eligible records for the same reporting economies and years |
| reference_exports.csv | 49,890 | Sum of eligible exports by year and six-digit product across the wider source pool |
| coverage.csv | 2,300 | Counts by reporter and year, including exclusions and selected records |

The draw is a computational benchmark. Joining both partitions on the row axis restores 989,780 unique country-product-year observations. Load HS identifiers as strings to retain leading zeros. The wider reference uses 230 distinct reporters over the period. The audit reports 12,004 rows outside the filtered WITS H0 catalogue. Another 17 rows labelled ANS were excluded from the reporter list. Aggregates describe the observed reference, which can differ from worldwide totals. No missing product is assumed to be a zero export.

## Concentration

Aggregate dollar flows at 2, 4 and 6 digits before calculating shares. Sum squared shares for HHI and use natural logs for Shannon entropy. The inverse HHI and exponential of entropy are effective product counts. Within a fixed basket, HHI cannot increase with finer classifications. The script checks this and verifies uniqueness, sample size and reference consistency.

The sample had a larger HS6 HHI in 176 of 200 comparisons. Median HHI was 0.01756 in the sample and 0.00980 in the eligible basket. This describes one draw. Estimating expected sampling bias would require repeated draws.

## Outputs

The analysis writes three files to results/empirical/. Use concentration.csv for export concentration by classification level and sample_effect.csv for paired comparisons. The file rca.csv reports HS6 revealed comparative advantage as each product’s share of the economy’s eligible exports divided by its share of the wider reference exports for the same year.

## Data provenance and reuse

The Growth Lab at Harvard University (2019). [International Trade Data (HS, 92)](https://doi.org/10.7910/DVN/T4CHWJ). Harvard Dataverse. The [DataCite registration](https://api.datacite.org/dois/10.7910/DVN/T4CHWJ) lists version 18.0 with [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). This identifies the checked record. The source CSV did not carry an independent release identifier.

These CSVs are author-prepared subsets and aggregations of Growth Lab trade data, not original releases. The Growth Lab processes UN Comtrade data. See [The Atlas of Economic Complexity](https://atlas.hks.harvard.edu/data-downloads/), Harvard Kennedy School, and [WITS nomenclature documentation](https://wits.worldbank.org/product_concordance.html). The selection, filtering, analysis and interpretation are independent of those institutions. No institutional endorsement is implied. The dataset dedication does not license unrelated files or third-party software.
