# Real-data validation protocol

The committed AERIS benchmark is synthetic. A public-data result may be added only after the complete KTH archive is downloaded from the canonical Zenodo record, its MD5 digest is verified, and the experiment is executed with a frozen class mapping.

## Required controls

1. Download with `python download_kth.py`. The script verifies the exact filename and published MD5 digest.
2. Inspect the archive without enabling pickle deserialization. If the NPY container holds objects, convert it in an isolated environment after independently reviewing the publisher's loader.
3. Map only `drone` and `bird` records. Exclude every human-labelled record before feature extraction and retain an exclusion count in the report.
4. Split by acquisition session or sequence identifier. Adjacent scan segments from one sequence cannot cross train, calibration and test partitions.
5. Freeze preprocessing, temperature and rejection threshold before opening the test partition.
6. Report class counts, session counts, missing records, confidence intervals and per-condition performance. Label the result as a public-dataset benchmark rather than field validation.

The published archive is approximately 1.6 GB and is intentionally absent from Git. Its CC BY 4.0 attribution remains mandatory.

