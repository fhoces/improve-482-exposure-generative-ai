# Improvement of "Occupational Heterogeneity in Exposure to Generative AI" (Felten, Raj and Seamans)

Working paper of April 2023.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. The authors posted their data
and their code, but the code needs Stata. This work translates to Python the part that scores how exposed each of 774 occupations is to
language modeling and to image generation. All 1,548 scores equal the ones printed in the paper, at three decimals. Everything is in
`improved/`. It holds none of the authors' files.

## Related studies by the same authors

They use the same formula and the same data repository. Each improvement runs alone. One result should not be counted twice.

- "How will Language Modelers like ChatGPT Affect Occupations and Industries?" (its language score is the same as the one here): https://github.com/fhoces/improve-264-language-modelers-occupations
- "Occupational, industry, and geographic exposure to artificial intelligence" (the original score of 2021): https://github.com/fhoces/improve-61-occupational-exposure-ai

## Where to get the original materials

- **The paper**: https://www.econbiz.de/Record/occupational-heterogeneity-in-exposure-to-generative-ai-felten-edward/10014345039 (catalogue
  record).
- **The authors' data and code** (public, no sign-in, no license stated): https://github.com/AIOE-Data/AIOE. The version used is
  https://github.com/AIOE-Data/AIOE/archive/adca5fc2cd0e9a659ff05278b7fa7a53f4f324c1.zip. Files and checksums: `improved/inputs/SOURCES.tsv`.

## Running

Download the zip above, unpack it in a folder of your choice, and rename the unpacked folder to `AIOE-main`. Save the paper as `paper.pdf` in
the same folder. Then, from the folder `improved/`:

```
python3 code/run_all.py <the folder that holds AIOE-main and paper.pdf>
```

Python 3 with pandas, numpy, openpyxl and PyMuPDF. It takes a few seconds. The program makes the full list,
`out/generative_ai_aioe.csv`. It repeats the authors' published lists row by row, so it is not kept here. The result of every check is in
`improved/out/checks.txt`.

One printed side number is not reproduced: the correlation of the two scores, printed 0.734 and computed 0.739. The main result does not
use it.
