# Improvement report: Exposure of occupations to generative AI

| | |
|---|---|
| Study | Occupational Heterogeneity in Exposure to Generative AI |
| Authors | Edward Felten, Manav Raj and Robert Seamans, 2023 |
| Version used | Working paper of April 2023, 69 pages, https://www.econbiz.de/Record/occupational-heterogeneity-in-exposure-to-generative-ai-felten-edward/10014345039 (catalogue record) |
| Census score before | 3 of 6: licensed software, needs Stata |
| Census score after | 5 of 6: runs from the processed data the authors posted and the main output matches; marks "our translation" and "the authors' processed data". |
| Date | 24 December 2026 |
| Done by | Claude Opus 5.6, from a plan by the same model, and checked by a second agent, under the census project's improvement protocol |
| Cost | 1.96 dollars at API list prices: 1.07 for the searches, the code and its checks and 0.89 for the second check and this repository. The same agents did another study at the same time, and the cost is divided between the studies |

## 1. Summary
The authors posted their data and code, but the code needs Stata, a paid program. This work translates to Python the part that
scores how exposed each occupation is to language modeling and to image generation. All 1,548 scores equal the ones printed in the
paper, at three decimals, which moves the study from 3 to 5 of 6.

## 2. What the authors published
- **GitHub**, https://github.com/AIOE-Data/AIOE, no license stated: two Stata programs, the data they read, and three Excel files
  of results. The paper names it. The version used is commit adca5fc of 3 June 2024. On 24 December 2026 the newest version was of
  22 December 2026. It changes only the README. All files used here are identical in both.
- **One author's page on the measure**, https://robertseamans.com/ai-exposure/: points to the same repository.
- Zenodo, OSF and Harvard Dataverse, searched by title on 18 November 2026: nothing from the authors. openICPSR and Hugging Face
  were not searched.

## 3. What was improved
- **The two scores** (`code/occupation_scores.py`). One AI application gets a weight of 1 and the nine others 0. The program combines
  this with the authors' table that links applications to 52 human abilities, and with how much each occupation uses each ability
  (O*NET). The result is standardized over 774 occupations.
- **The joined table** of the original, the language and the image score (`code/run_all.py`).
- **The comparison** with the authors' two workbooks, with both lists printed in the paper and with six numbers in its text. No
  program of the authors writes the workbooks or the lists.

Two other studies by the same authors use the same formula and the same repository. The three reports share code, and one result
should not be counted twice:

- "How will Language Modelers like ChatGPT Affect Occupations and Industries?", improved at
  https://github.com/fhoces/improve-264-language-modelers-occupations. **The language score is the same in both studies.**
- "Occupational, industry, and geographic exposure to artificial intelligence", the original score of 2021, improved at
  https://github.com/fhoces/improve-61-occupational-exposure-ai.

What is only here: the image score, the join of the scores, and the comparison with the two lists of this paper.

## 4. How it was checked
The checks were written and run by the agent that wrote the code. A second agent then wrote its own version of the scores from the
authors' program, before it opened this code, and ran everything again. Its scores are the same (largest gap 0.0000001). It also
planted errors in copies of the code, and the checks caught them. The match rule was fixed before the first run. All lines are in
`out/checks.txt`.

- **Main output, printed lists (PDF pages 18 to 69): passed.** The same 774 occupations in each list. 774 of 774 language scores and
  774 of 774 image scores equal the printed ones at three decimals. All ranks are the same too. One image score is a rounding tie
  (section 6).

| List | Rank | SOC code | Printed | This work |
|---|---|---|---|---|
| Language modeling | 1 | 41-9041 | 1.926 | 1.926 |
| Language modeling | 774 | 51-6021 | -1.854 | -1.854 |
| Image generation | 1 | 27-1025 | 2.421 | 2.421 |
| Image generation | 774 | 27-2031 | -3.655 | -3.655 |

- **Main output, the authors' two workbooks: passed.** 774 of 774 for each score. The largest gap before rounding is 0.0000005.
- **Correlation with the original score (PDF page 10): passed.** Language 0.979 printed, 0.97898 here. Image 0.853 printed, 0.85318
  here.
- **Correlation between the two scores (PDF page 10): the numbers do not agree.** Printed 0.734, computed 0.739, here and from the
  scores in the authors' two workbooks.
- **Spread of the raw scores, as a share of the mean (PDF page 2): passed.** Language 14.6% printed, 14.606% here. Image 4.6%
  printed, 4.592% here.
- **Higher mean raw score for language, p below 0.01 (PDF page 2): passed.** Means 0.5860 and 0.5550.
- **Wrong versions: all fail, as they should.** The scores of one application against the list or the workbook of the other: 1 of 774
  equal.
- **Clean copy: passed.** A run in an empty folder gives identical files. With an input removed, the program stops with a message.
- **Last lines of the program:** main result passed; other checks, 5 of 6 passed. The one that did not is the correlation of 0.734.

The language half was not a surprise: it had been matched on 22 December 2026 for the first study named above. The image half was
computed here for the first time.

## 5. What it does not do
- It does not start from raw data. The table that links AI applications to abilities is an average of survey answers, and the answers
  are not published. The O*NET file is the authors' extract. This is why the level is 5 and not 6.
- It does not draw Figures 1 and 2 or make the regression tables. For the first panel of Figure 1 it gives only a slope: 1,000 dollars
  more in median salary goes with 0.017 more in the language score and 0.021 more in the image score (667 occupations). The paper
  prints no number to compare with.
- It does not make the scores by industry in the two workbooks.
- It scores 774 of the 841 occupations in the authors' list. The others have no O*NET abilities. The authors' program leaves them out
  too.
- The occupation codes are those of the 2010 classification. The README of the authors' repository, in its version of 22 December 2026,
  says that 88 of the 774 do not exist in the 2018 one.
- Stata itself was not run.

## 6. Choices the paper does not state
All are in `out/choices.tsv`. The ones that matter most:

- **Occupations with several O*NET codes.** The authors' program averages the top and the bottom of the ratio first, then divides. The
  program is followed.
- **Precision.** Stata stores new numbers in single precision. The translation does the same. In double precision one language score
  (SOC 11-9013) rounds the other way.
- **Rounding.** Halves are rounded away from zero, as Excel shows them. One image score (SOC 47-2171) is -1.9685 in the authors'
  workbook and -1.969 in the paper. With the other way of rounding it would not match.

## 7. How to get the data
All inputs are public. The data: https://github.com/AIOE-Data/AIOE/archive/adca5fc2cd0e9a659ff05278b7fa7a53f4f324c1.zip. Unpack it in the
inputs folder and name the unpacked folder `AIOE-main`. The paper: through the catalogue record above, saved as `paper.pdf` in the same
folder. The files read and their checksums are in `inputs/SOURCES.tsv`. The repository of this improvement holds no data.

## 8. How to run it
Python 3 with pandas, numpy, openpyxl and PyMuPDF. Run with Python 3.11.11, pandas 2.2.3, numpy 1.26.4, openpyxl 3.1.5 and PyMuPDF
1.27.2. It takes a few seconds.

From the folder `improved/`:

```
python3 code/run_all.py <inputs folder>
```

## 9. Files
- `code/`: the translation, the comparison and small helpers.
- `inputs/SOURCES.tsv`: files, addresses and checksums.
- `log/`: what was fixed before the run, the first run, and the software used.
- `out/`: checks and choices. The program also writes `generative_ai_aioe.csv`. It repeats the authors' published lists row by row, so
  it is not in the repository.
