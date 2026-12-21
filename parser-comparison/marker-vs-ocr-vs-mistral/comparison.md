# PDF parser comparison

Documents: **5**. Parsers: **marker, mistral-ocr, cloudflare-ai, ocr**. Pairwise comparisons: **6**.

These numbers measure agreement between parser outputs, not accuracy. The right-hand parser in each pair is only the denominator for WER and CER; no output has been verified against the PDF. The input Markdown and PDF files are not changed.

OSA's `MarkdownSectionParser` supplies sections. The script removes chunk comments, `<file>` wrapper lines, and standalone integer lines from comparison copies. Title matches are one-to-one: exact names first, then casefolded whitespace-normalized names. Exact matches in the same order are paired first. Heading F1 is `2 × matched titles / (parser sections + reference sections)`. Order counts use a longest common subsequence of heading titles.

Body WER/CER compare rendered text between headings for **exact-title pairs only**. Empty reference bodies and unmatched or normalized-only headings are excluded from pooled body rates. Whole-document WER/CER compare all rendered text, including heading text. Rates may exceed 100% when the parser inserts much more text than the reference. Word edits use Unicode word tokens; character edits use NFC normalization and collapsed whitespace.

- **cloudflare-ai** has up to 55 document metadata or page headings in one paper. OSA counts them as sections; inspect the heading rows before interpreting its heading F1.

## Overall by parser pair

| Parser → reference | Sections | Exact / normalized titles | Heading F1 exact / normalized | Exact body pairs scored | Pooled body WER / CER | Whole text WER / CER |
|---|---:|---:|---:|---:|---:|---:|
| mistral-ocr → marker | 91 / 73 | 54 / 62 | 65.85% / 75.61% | 49 / 54 | 19.87% / 17.61% | 10.84% / 9.01% |
| cloudflare-ai → marker | 121 / 73 | 0 / 1 | 0.00% / 1.03% | 0 / 0 | n/a / n/a | 15.70% / 12.09% |
| ocr → marker | 71 / 73 | 59 / 61 | 81.94% / 84.72% | 56 / 59 | 51.98% / 48.06% | 29.98% / 26.30% |
| mistral-ocr → cloudflare-ai | 91 / 121 | 1 / 1 | 0.94% / 0.94% | 0 / 1 | n/a / n/a | 15.88% / 11.17% |
| mistral-ocr → ocr | 91 / 71 | 51 / 57 | 62.96% / 70.37% | 46 / 51 | 61.28% / 57.32% | 27.15% / 23.43% |
| cloudflare-ai → ocr | 121 / 71 | 0 / 1 | 0.00% / 1.04% | 0 / 0 | n/a / n/a | 31.89% / 26.42% |

Pooled rates weight longer papers more. These macro rates give each paper equal weight:

| Parser → reference | Mean body WER / CER | Mean whole WER / CER |
|---|---:|---:|
| mistral-ocr → marker | 22.39% / 19.78% | 13.16% / 10.65% |
| cloudflare-ai → marker | n/a / n/a | 17.58% / 13.53% |
| ocr → marker | 53.74% / 50.35% | 26.88% / 24.27% |
| mistral-ocr → cloudflare-ai | n/a / n/a | 18.18% / 12.53% |
| mistral-ocr → ocr | 51.09% / 47.37% | 23.08% / 19.74% |
| cloudflare-ai → ocr | n/a / n/a | 28.35% / 22.97% |

## Per document

| Document | Parser → reference | Sections | Exact / normalized titles | Exact order LCS | Unmatched parser / reference | Body WER / CER | Whole WER / CER |
|---|---|---:|---:|---:|---:|---:|---:|
| W2267066452 | mistral-ocr → marker | 8 / 6 | 3 / 3 | 3 | 5 / 3 | 32.85% / 28.52% | 15.27% / 11.03% |
| W2267066452 | cloudflare-ai → marker | 7 / 6 | 0 / 0 | 0 | 7 / 6 | n/a / n/a | 13.69% / 8.99% |
| W2267066452 | ocr → marker | 6 / 6 | 6 / 6 | 6 | 0 / 0 | 20.40% / 16.08% | 19.09% / 14.64% |
| W2267066452 | mistral-ocr → cloudflare-ai | 8 / 7 | 0 / 0 | 0 | 8 / 7 | n/a / n/a | 16.64% / 10.97% |
| W2267066452 | mistral-ocr → ocr | 8 / 6 | 3 / 3 | 3 | 5 / 3 | 35.82% / 33.28% | 18.70% / 15.39% |
| W2267066452 | cloudflare-ai → ocr | 7 / 6 | 0 / 0 | 0 | 7 / 6 | n/a / n/a | 25.38% / 18.82% |
| W2598816345 | mistral-ocr → marker | 21 / 12 | 11 / 11 | 11 | 10 / 1 | 31.27% / 27.70% | 19.83% / 14.82% |
| W2598816345 | cloudflare-ai → marker | 14 / 12 | 0 / 0 | 0 | 14 / 12 | n/a / n/a | 22.10% / 13.01% |
| W2598816345 | ocr → marker | 13 / 12 | 8 / 8 | 8 | 5 / 4 | 89.55% / 78.62% | 27.59% / 24.07% |
| W2598816345 | mistral-ocr → cloudflare-ai | 21 / 14 | 0 / 0 | 0 | 21 / 14 | n/a / n/a | 24.75% / 11.28% |
| W2598816345 | mistral-ocr → ocr | 21 / 13 | 10 / 10 | 10 | 11 / 3 | 60.03% / 54.11% | 29.79% / 23.59% |
| W2598816345 | cloudflare-ai → ocr | 14 / 13 | 0 / 0 | 0 | 14 / 13 | n/a / n/a | 35.24% / 25.23% |
| W2892214166 | mistral-ocr → marker | 27 / 24 | 21 / 21 | 21 | 6 / 3 | 30.14% / 28.04% | 20.06% / 18.70% |
| W2892214166 | cloudflare-ai → marker | 32 / 24 | 0 / 0 | 0 | 32 / 24 | n/a / n/a | 36.03% / 32.59% |
| W2892214166 | ocr → marker | 22 / 24 | 21 / 21 | 20 | 1 / 3 | 106.03% / 109.64% | 61.30% / 60.52% |
| W2892214166 | mistral-ocr → cloudflare-ai | 27 / 32 | 0 / 0 | 0 | 27 / 32 | n/a / n/a | 34.19% / 29.14% |
| W2892214166 | mistral-ocr → ocr | 27 / 22 | 19 / 19 | 18 | 8 / 3 | 52.06% / 50.48% | 37.52% / 34.58% |
| W2892214166 | cloudflare-ai → ocr | 32 / 22 | 0 / 0 | 0 | 32 / 22 | n/a / n/a | 45.60% / 40.54% |
| W2967457573 | mistral-ocr → marker | 12 / 14 | 12 / 12 | 12 | 0 / 2 | 2.89% / 2.52% | 3.36% / 2.74% |
| W2967457573 | cloudflare-ai → marker | 13 / 14 | 0 / 0 | 0 | 13 / 14 | n/a / n/a | 6.75% / 6.25% |
| W2967457573 | ocr → marker | 12 / 14 | 11 / 11 | 11 | 1 / 3 | 14.57% / 13.98% | 1.52% / 1.03% |
| W2967457573 | mistral-ocr → cloudflare-ai | 12 / 13 | 0 / 0 | 0 | 12 / 13 | n/a / n/a | 6.42% / 5.37% |
| W2967457573 | mistral-ocr → ocr | 12 / 12 | 11 / 11 | 11 | 1 / 1 | 16.44% / 15.80% | 3.51% / 3.07% |
| W2967457573 | cloudflare-ai → ocr | 13 / 12 | 0 / 0 | 0 | 13 / 12 | n/a / n/a | 6.63% / 6.47% |
| W2995962548 | mistral-ocr → marker | 23 / 17 | 7 / 15 | 7 | 8 / 2 | 14.79% / 12.14% | 7.30% / 5.94% |
| W2995962548 | cloudflare-ai → marker | 55 / 17 | 0 / 1 | 0 | 54 / 16 | n/a / n/a | 9.32% / 6.81% |
| W2995962548 | ocr → marker | 18 / 17 | 13 / 15 | 13 | 3 / 2 | 38.17% / 33.43% | 24.92% / 21.07% |
| W2995962548 | mistral-ocr → cloudflare-ai | 23 / 55 | 1 / 1 | 1 | 22 / 54 | n/a / n/a | 8.89% / 5.89% |
| W2995962548 | mistral-ocr → ocr | 23 / 18 | 8 / 14 | 8 | 9 / 4 | 91.10% / 83.15% | 25.90% / 22.07% |
| W2995962548 | cloudflare-ai → ocr | 55 / 18 | 0 / 1 | 0 | 54 / 17 | n/a / n/a | 28.92% / 23.80% |

## Files

`summary.csv` has one row per paper and parser pair, including PDF and Markdown SHA-256 hashes and metric counts. `sections.csv` has matched and unmatched heading rows with body edit counts. Both are in `marker-vs-ocr-vs-mistral/`.
