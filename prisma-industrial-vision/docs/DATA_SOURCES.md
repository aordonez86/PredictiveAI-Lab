# Dataset provenance and restrictions

Park, J., Jung, W.K., and Kim, H. (2026), *StitchingNet-Seg: a semantic segmentation dataset of industrial sewing stitch defects*, Scientific Data, DOI https://doi.org/10.1038/s41597-026-08496-2. Authors' repository https://github.com/hyungjungkim/StitchingNet-Seg explicitly declares CC BY 4.0 for the data. Figshare version 5 https://doi.org/10.6084/m9.figshare.31222708.v5, file 71541556, archive MD5 4a72707e58069a793ebd85287c4e81e9 (479,011,280 bytes), downloaded 2026-12-04 and checksum verified. The Figshare API license field is null. The author statement supports research access; confirm the terms of this specific archive before commercial reuse. No source images, masks or model weights are redistributed. The public report contains aggregate evaluation results; the public demo is original procedural data.

Official train/val/test files are present. The audit checks IDs, image/mask decode, dimensions, binary foreground consistency, exact mask values, file SHA-256, mask SHA-256 and 64-bit dHash. Any image hash or equal dHash shared across official partitions causes all implicated records to be excluded. Equal dHash is a conservative collision screen, not proof of duplicate physical garments. No garment/roll/group ID was available in the split metadata used. Independent physical group validation is still required. The manifest is regenerated locally and excluded from Git. Images and masks are resized to 112x112 (bilinear for image, nearest for mask); no foreground was lost among audited records. The task is binary, pooling source defect classes 1, 2, 3, 4, 5, 7, 10. Normal class 0 has verified empty masks.

Download:
```sh
curl -fL https://ndownloader.figshare.com/files/71541556 -o StitchingNet-Seg.zip
python src/prisma.py StitchingNet-Seg.zip
```

Research alternatives: VisA (https://github.com/amazon-science/spot-diff, CC BY 4.0) and MVTec AD (https://www.mvtec.com/research-teaching/datasets/mvtec-ad, noncommercial license). Neither is integrated in this release.
