# Real-data validation protocol

The committed SONORA result is synthetic. The ITU ARIS Lab corpus is an optional public-data benchmark under CC BY 4.0.

## Required controls

1. Download the complete snapshot and record its revision identifier.
2. Validate every segment against the publisher's `groups.json` source-interval mapping.
3. Use the publisher's interval-disjoint or temporal split. Insert a calibration partition by whole source group. Adjacent or overlapping windows cannot cross partitions.
4. Store no raw audio in Git. Run feature extraction locally and retain only aggregate metrics and non-reversible summaries.
5. Audit for speech before any organizational pilot. Delete or quarantine speech-bearing recordings under an approved retention policy. SONORA does not transcribe speech.
6. Freeze preprocessing, model and decision threshold before opening the test partition.
7. Report source groups, class counts, recording conditions, false alerts per monitored hour, precision-recall metrics and confidence intervals.

The dataset publisher reports 5,491 one-second segments with 50% overlap. A random segment split can place adjacent audio from the same source interval on both sides of the evaluation boundary.

