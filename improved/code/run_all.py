"""One command for everything:  python3 code/run_all.py <inputs folder>

The inputs folder holds the authors' repository as AIOE-main/ and the working paper as paper.pdf (see inputs/SOURCES.tsv).
Results go to out/. The scores are computed first, from the .dta files only. The workbooks and the paper are opened after that, to compare.
"""
import os
import re
import sys
from math import erfc, sqrt

import fitz
import numpy as np
import pandas as pd

from common import Log, compare, need, shown
from occupation_scores import ability_scores, occupation_scores

if len(sys.argv) != 2:
    raise SystemExit("use: python3 code/run_all.py <inputs folder>")
G, I = "AIOE-main/Generative AI/", "AIOE-main/Input/"
F = need(sys.argv[1], G + "application_variations.dta", G + "abilities_2020.dta", I + "mturk_mapping_matrix.dta", I + "occ_title_2020.dta",
         "AIOE-main/Language Modeling AIOE and AIIE.xlsx", "AIOE-main/Image Generation AIOE and AIIE.xlsx", "paper.pdf",
         G + "occ_salary_data_2021.dta")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
os.makedirs(OUT, exist_ok=True)
log = Log()

# ---- the scores (Generative AI Master.do, lines 7 to 124), one run per set of applications
variations = pd.read_stata(F[0])
abilities, matrix, titles = (pd.read_stata(f) for f in F[1:4])
short = {"binary_all": "aggregate", "only_languagemodeling": "lm", "only_generatingimages": "ig"}
table = None
for sample, name in short.items():
    w = variations[["applications", sample]].rename(columns={sample: "score"})  # lines 13 to 15
    log.say(f"column {sample}: applications with a weight other than 0: {', '.join(w.loc[w['score'] != 0, 'applications']) if name != 'aggregate' else (w['score'] != 0).sum()}")
    one = occupation_scores(abilities, ability_scores(w, matrix), titles, marks=False, report=log.say if table is None else lambda s: None)
    one = one.rename(columns={"raw_score": f"raw_{name}_aioe", "score": f"{name}_aioe"})
    if table is None:
        table = one
    else:  # the merge of the three files, lines 127 to 147; the authors drop no row, so a row on one side only would be an error
        table = table.merge(one.drop(columns="occ_title"), on="occ_code", how="outer", validate="1:1")
        if table.isna().any().any():
            raise SystemExit("an occupation is missing in one of the three scores")
table.to_csv(os.path.join(OUT, "generative_ai_aioe.csv"), index=False)
ours = table.set_index("occ_code")

# ---- the two workbooks
sheets = {"lm": pd.read_excel(F[4], sheet_name="LM AIOE").set_index("SOC Code")["Language Modeling AIOE"],
          "ig": pd.read_excel(F[5], sheet_name="IG AIOE").set_index("SOC Code")["Image Generation AIOE"]}

# ---- the two printed lists: rank, SOC code, title, score. Rows are read from the text of the pages.
pages = [p.get_text() for p in fitz.open(F[6])]
heads = {"lm": "SORTED BY LANGUAGE MODELING EXPOSURE SCORE", "ig": "SORTED BY IMAGE GENERATION EXPOSURE SCORE"}
start = {k: next(i for i, t in enumerate(pages) if h in re.sub(r"\s+", " ", t)) for k, h in heads.items()}
span = {"lm": range(start["lm"], start["ig"]), "ig": range(start["ig"], len(pages))}
printed = {}
for k, pp in span.items():
    text = "\n".join(pages[i] for i in pp)
    rows = re.findall(r"\n(\d{1,3}) ?\n(\d\d-\d{4}) (.*?)\n(-?\d\.\d{3})(?= ?\n)", text, re.S)
    p = pd.DataFrame(rows, columns=["rank", "occ_code", "title", "printed"]).astype({"rank": int})
    log.say(f"printed list {k}: PDF pages {pp[0] + 1} to {pp[-1] + 1}, {len(p)} rows, ranks 1 to 774 with no gap: {list(p['rank']) == list(range(1, 775))}")
    printed[k] = p.set_index("occ_code")

word = {"lm": "language modeling", "ig": "image generation"}
for k in ("lm", "ig"):
    r = compare(ours[f"{k}_aioe"], sheets[k])
    log.check(f"1. {word[k]}, workbook: same 774 codes, every score equal at three decimals", r["keys"] and r["n"] == 774 and r["equal"] == 774,
              f"{r['equal']} of {len(sheets[k])} equal; codes the same: {r['keys']}; largest gap before rounding {r['gap']:.1e}", main=True)
    for c, x, y in r["misses"]:
        log.say(f"      {c}: ours {x:.7f}, theirs {y:.7f}")
for k in ("lm", "ig"):
    p, o = printed[k], ours[f"{k}_aioe"]
    keys = set(p.index) == set(o.index) and p.index.is_unique
    miss = [c for c in p.index if c not in o.index or shown(o[c]) != p["printed"][c]]
    log.check(f"2. {word[k]}, list printed in the paper: same 774 codes, every score equal at three decimals", keys and len(p) == 774 and not miss,
              f"{len(p) - len(miss)} of {len(p)} equal; codes the same: {keys}", main=True)
    for c in miss:
        log.say(f"      {c}: ours {o[c]:.7f}, the authors' workbook {sheets[k][c]:.7f}, printed {p['printed'][c]}")
    rank = o.rank(ascending=False, method="first").astype(int)
    log.say(f"      ranks that differ from the printed ones: {int((rank[p.index] != p['rank']).sum())}")
    for c in (p.index[0], p.index[-1]):
        log.say(f"      rank {p['rank'][c]}, {c}: ours {shown(o[c])}, printed {p['printed'][c]}")

# ---- numbers printed in the text
for a, b, target, place in (("lm", "aggregate", "0.979", "10"), ("ig", "aggregate", "0.853", "10"), ("ig", "lm", "0.734", "10")):
    v = np.corrcoef(ours[f"{a}_aioe"], ours[f"{b}_aioe"])[0, 1]
    log.check(f"3. correlation {a} with {b} (PDF p. {place})", shown(v) == target, f"ours {v:.5f}, printed {target}")
log.say(f"      the same correlation from the scores in the authors' two workbooks: ig with lm {sheets['ig'].corr(sheets['lm']):.5f}")
for k, target in (("lm", "14.6"), ("ig", "4.6")):
    x = ours[f"raw_{k}_aioe"]
    v = 100 * x.std(ddof=1) / x.mean()
    log.check(f"4. {word[k]}: standard deviation of the raw score in percent of its mean (PDF p. 2)", shown(v, 1) == target, f"ours {v:.3f}, printed {target}")
d = ours["raw_lm_aioe"] - ours["raw_ig_aioe"]
t = d.mean() / (d.std(ddof=1) / sqrt(len(d)))
p_value = erfc(abs(t) / sqrt(2))  # normal approximation, 773 degrees of freedom
log.check("5. mean raw score higher for language, p < 0.01 (PDF p. 2, lines 150 to 152 of the do-file)", d.mean() > 0 and p_value < 0.01,
          f"means {ours['raw_lm_aioe'].mean():.4f} and {ours['raw_ig_aioe'].mean():.4f}, paired t {t:.2f}, p {p_value:.1e}")

# ---- the tests that must fail the rule
for a, b in (("lm", "ig"), ("ig", "lm")):
    r = compare(ours[f"{a}_aioe"], sheets[b])
    log.check(f"6. Must fail: {word[a]} scores against the {word[b]} workbook", r["equal"] < 774, f"fails the rule, {r['equal']} of 774 equal; largest gap {r['gap']:.3f}", main=True)
    n = sum(shown(ours[f"{a}_aioe"][c]) == v for c, v in printed[b]["printed"].items())
    log.check(f"6. Must fail: {word[a]} scores against the {word[b]} printed list", n < 774, f"fails the rule, {n} of 774 equal", main=True)

# ---- Figure 1, first panel: the slope only; the paper prints no number for it (lines 164 to 186)
s = table.merge(pd.read_stata(F[7])[["occ_code", "median_salary_2021"]], on="occ_code", how="left").dropna(subset="median_salary_2021")
for k in ("lm", "ig"):
    x, y = s["median_salary_2021"], s[f"{k}_aioe"]
    b = np.cov(x, y, ddof=1)[0, 1] / x.var(ddof=1)
    log.say(f"7. Figure 1, no target: {word[k]} score on median salary, {len(s)} occupations: {b:.4f} per 1,000 dollars, correlation {np.corrcoef(x, y)[0, 1]:.3f}")

sys.exit(log.write(os.path.join(OUT, "checks.txt")))
