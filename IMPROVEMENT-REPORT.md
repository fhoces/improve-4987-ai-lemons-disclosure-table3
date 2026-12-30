# Improvement report: When Life Gives You AI (market for lemons)

| | |
|---|---|
| Study | When Life Gives You AI, Will You Turn It Into A Market for Lemons? Understanding How Information Asymmetries About AI System Capabilities Affect Market Outcomes and Adoption |
| Authors | Alexander Erlei, Federico Cau, Radoslav Georgiev, Sagar Kumar, Kilian Bizer, Ujwal Gadiraju, 2026 |
| Version used | arXiv version 1, 29 January 2026, https://arxiv.org/abs/2601.21650 |
| Census score before | 3 of 6: inputs not published. The authors posted their raw experiment tables and their analysis code, but every script starts from a merged file of all trials that is not posted and that no posted script builds. |
| Census score after | 6 of 6, by the ruling of the project lead (29 December 2026): the Low and Medium results decide (the authors' scripts, unchanged, run on a merged file rebuilt from the posted raw answers, and give every printed digit of them); the High density result is a side number that misses; marks "merged file rebuilt from the posted tables" and "two users of one cell not identified: high density misses" |
| Date | 29 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 5.11 dollars at API list prices: 2.70 for the searches, the code and its checks and 2.41 for the second check and this repository |

## 1. Summary
The authors posted the raw tables of their online experiment and their analysis scripts, but not the merged file of all trials that the scripts read. This improvement rebuilds that file from the posted tables and from the table of AI systems in the authors' posted app code, then runs the authors' scripts unchanged. The main result of Table 3 (the gain in task coins from partial disclosure at low and medium shares of low-quality AI systems) comes out to every printed digit, standard errors included; the high-density numbers miss. The posted data hold two more users in that cell (Partial disclosure, High density) than the paper reports, and neither the paper nor the posted code says which 50 of the 52 enter Table 3.

## 2. What the authors published
On their OSF project (qsaun, opened through the view-only link printed in the paper): three zip files. "Data": seven raw tables exported from the experiment's database (users, trials, completions, final comments, pre-task answers, belief questions, AI systems hovered). "Analysis Code": six Python and R scripts. "Implementation Code": the source of the web app used in the experiment, with the table of the 30 simulated AI systems (accuracy, data quality and the low-quality flag). The pre-registration (OSF 95nbv) holds no files. The census project's earlier search (25 December 2026) found no other materials on arXiv, GitHub, Zenodo or Hugging Face; the publisher's page refused the script. No new search was made for this improvement beyond the package already on file.

## 3. What was improved
The merged file. Our code joins the posted trial table with the users table, the completion table, the final comments and the pre-task answers, and adds the low-quality flag of each chosen AI system, looked up by its identifier in the app's table of AI systems. It keeps the users for whom the app wrote a completion record, which the app does only after ten trials in each of the three tasks. Folder `code/` (build_merged.py).

The authors' scripts. The three scripts that lead to Table 3 (data cleaning, helper variables, analysis) are copied byte for byte, checked by sha256, and run in that order on the merged file. Table 3 is read from the summaries they print. Folder `code/` (run_all.py).

Our own Table 3. A short independent version of the Table 3 regressions, written from the paper's description, agrees with the authors' script to every digit the script prints. Folder `code/` (table3_ours.py).

## 4. How it was checked
- Structural checks on the merged file, all passed: 332 users; cells of 50, 50, 50, 50, 50, 52 and 30; 30 distinct trials for each user; for every user, 30 coins times the correct trials equals the coin total the app stored; every trial delegated to an AI names a system of the user's own density; no trial without AI names a system.
- Four planted errors, written before the first run, each failed at least one check: a shifted merge key, a filter that keeps every user with any trial, coins counted from delegation instead of correct answers, and the low-quality flag looked up in the wrong density's list.
- Against the printed Table 3 (PDF page 16), rule frozen before the run (within 4 percent and rounding to the printed three decimals): Low density, Partial 36.400 (7.159), N 300: match on coefficient, standard error and N. Medium density, Partial 23.800 (5.835), N 300: match on all three.
- Side numbers, all on 52 Partial-High users: High density Partial 7.708 (6.790), N 306, against 8.000 (6.878), N 300: miss. Three-way High model: Partial 7.708 (6.783) against 8.000 (6.871): miss; Full 91.400 (10.530) against 91.400 (10.531): the coefficient matches, the standard error misses in the third decimal; N 396 against 390.
- Diagnostics run after the result, not deciding anything: over all 1,326 ways of removing two of the 52 Partial-High users, the High Partial coefficient ranges from 5.4 to 10.4; 36 of them (any two of nine users) give every printed High number. A stand-in rule (remove the two who started last) gives 8.400, not 8.000.
- The whole chain ran a second time from a clean copy, with the same outputs.
- Second check (another agent, 29 December 2026): its own code, written from the paper and the frozen note before it opened ours, gives the same sample (332 users, the same cells) and the same Table 3 to every printed digit, High density included. The whole chain ran again from a clean copy with the same outputs, and the three scripts of the authors were confirmed unchanged by sha256. It planted further errors: an inverted low-quality flag passed every check, so a check was added (among the AI systems chosen, 3, 6 and 9 of 10 per density are flagged, as the design in section 4.1.1 of the paper states); a filter on the users' final state (310 users) and coins counted by question instead of by task each fail a check. Disclosure labels swapped inside one density pass the structural checks and are caught only by the comparison with the printed table. Table 3 did not move.

## 5. What it does not do
It does not identify the two Partial-High users that are not in the paper's sample, so the High density column of Table 3 is not reproduced. It reproduces only Table 3; Tables 2 and 4 and the figures were not compared, although the merged file now lets the authors' other scripts run. It does not rebuild the app's randomisation or the experiment itself.

## 6. Choices the paper does not state
- Which users enter: those with a completion record (the app's own rule). Default taken. Gives exactly the printed 50 users in each Low and Medium cell.
- The two extra users in Partial x High: kept, since no rule is published. This is why the High numbers miss.
- Which numbers decide the level: the Low and Medium results, frozen before any coefficient was computed (the cell sizes had been seen), because only their sample is fully set by the posted files. The census score names all three densities as the main output, so the project lead ruled on this choice (29 December 2026): Low and Medium decide, High is a side number that misses.
- Columns of the merged file that Table 3 does not use (coins total, final comment, pre-task answers, low-quality flag): added as the authors' scripts expect them. No permutation column is added, as no script reads one.
Details: `out/choices.tsv` and `log/frozen.txt`.

## 7. How to get the data
All inputs are the authors' OSF project qsaun, reached through the view-only link in footnote 18 of the paper: m4l_data.zip, m4l_analysis.zip and m4l_code.zip (sha256 in `inputs/SOURCES.tsv`). No sign-in was seen. OSF refused scripted requests from some networks; the files were fetched through its API on 26 December 2026. The repository holds no data.

## 8. How to run it
Python 3 with pandas (2.2.3 used), numpy (1.26.4) and statsmodels (0.14.6). Put the three zip files in one folder, then:
From the folder `improved/`: `python3 code/run_all.py <folder with the zips> out` and `python3 test/compare_targets.py out`. Optional: `python3 test/planted_errors.py out/work` and `python3 test/diagnostic_high.py out`. About one minute.

## 9. Files
Nothing of the authors is copied; their files come from OSF. `improved/`: `code/` (the merged file, the run of the authors' scripts, our Table 3), `test/` (printed targets, comparison, planted errors, diagnostic), `out/checks.txt`, `out/choices.tsv`, `out/table3.tsv`, `out/targets_compare.txt`, and `log/frozen.txt` (the note written before the run). The merged file, the logs of the authors' scripts and the diagnostic's list of participants are made by the commands and are not in the repository.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 6 of 6, does not change.
