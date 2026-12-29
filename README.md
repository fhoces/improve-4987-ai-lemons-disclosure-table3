# Improvement of "When Life Gives You AI, Will You Turn It Into A Market for Lemons?" (Erlei, Cau, Georgiev, Kumar, Bizer and Gadiraju)

arXiv 2601.21650, version 1, 29 January 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. The authors posted the raw
tables of their experiment and their analysis scripts, but not the merged trial file that the scripts read. The Python code here, written by
the census project, rebuilds that file from the posted tables and the authors' app code, runs the authors' scripts unchanged, and compares
Table 3 with the paper. Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://arxiv.org/abs/2601.21650.
- **The authors' files**: their OSF project qsaun, through the view-only link printed in the paper (footnote 18):
  https://osf.io/qsaun/overview?view_only=42c81874313d4fb9899786fac847d24e. Three zip files: `m4l_data.zip` (folder Data),
  `m4l_analysis.zip` (folder Analysis Code) and `m4l_code.zip` (folder Implementation Code). Their sha256 are in `improved/inputs/SOURCES.tsv`.

## Running

Python 3 with pandas, numpy and statsmodels. From `improved/`, with the three zip files in one folder:

    python3 code/run_all.py <folder with the zips> out    # merged file, checks, the authors' scripts, Table 3
    python3 test/compare_targets.py out                    # comparison with the printed Table 3
    python3 test/planted_errors.py out/work                # planted errors must fail the checks

About one minute.
