Technical Debt Analyzer

A small web tool that looks at Python code and tells you which files are most likely to cause you trouble later.

Give it a folder, a .zip or a single .py file. It measures each file, checks it for known bad patterns, asks two trained models whether it looks like a Large Class or a Long Method, and combines everything into a LOW / MEDIUM / HIGH risk rating. Files are ranked so you know where to look first, and the whole project gets a pass or fail quality gate.

This is my final year project for the BSc (Hons) Computer Science and Software Engineering degree at the University of Bedfordshire.

Results page preview

What it does
Reads every .py file and parses it with Python's ast module. Files that cannot be parsed (for example, syntax errors) are listed as "not analysed" and never given a score.
Measures lines of code, cyclomatic complexity, maintainability index and Halstead metrics using Radon.
Flags four smells with rule-based detectors: long functions, magic numbers, poor naming and duplicated code.
Predicts Large Class and Long Method smells with two Random Forest models.
Scores each file from 0 to 1 and rates it LOW (below 0.33), MEDIUM (below 0.66) or HIGH.
Ranks the files, gives plain-language refactoring advice, and applies a project-level quality gate.
Getting started

Tested on macOS with Python 3.14.

bash
git clone https://github.com/samir-pun/technical-debt-analyzer.git
cd technical-debt-analyzer
python3 -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate
pip install -r requirements.txt
Run the web dashboard
bash
python3 -m src.app.app

Then open http://127.0.0.1:5001, upload a .py file or a .zip, and read the report. Uploads can be up to 500 MB. Inside a zip, only .py files are extracted, and folders such as venv, .git and node_modules are skipped.

Run it from the command line
bash
python3 -m src.pipeline path/to/project
Run the tests
bash
python3 -m pytest

Expected result: 71 passed, 1 expected failure. The expected failure documents a known Radon limitation: it returns zero Halstead values for functions that contain try/except.

How the risk score works
score = 0.35 x smell count factor
      + 0.25 x model probability
      + 0.25 x maintainability factor
      + 0.15 x complexity factor

Each factor is scaled from 0 to 1. The smell count is capped at 10 and complexity at 20.

The quality gate fails if any file is HIGH, if more than 50% of files are MEDIUM or HIGH, or if the average score is above 0.5.

All of these numbers live in src/config.py. I chose them by hand and they have not been validated against labelled data. Keeping them in one place is what made it possible to test how sensitive the ratings are to each choice (see below).

The models

I trained and compared Logistic Regression and Random Forest on the Python Code Smell Datasets by Sandouka and Aljamaan (2023, https://doi.org/10.5281/zenodo.7512516), which are included in data/raw/.

5-fold stratified cross-validation (F1 score):

Dataset	Logistic Regression	Random Forest
Large Class	0.771	0.839
Long Method	0.856	0.920

Random Forest did better on both, so it is the model the tool uses. Both beat the 0.75 F1 target I set in my proposal.

On a single 80/20 hold-out split, the Large Class model scored an F1 of 0.747, just under that target, so I treat the cross-validation figures as the more reliable ones.

To repeat the comparison: python3 -m src.ml.cross_validate To retrain the saved models: python3 -m src.ml.train (this overwrites src/ml/saved_models/)

Does it hold up on real code?

I ran the analyser on three well-known open-source projects and checked how stable the results were when I changed the weights and cut-offs.

Project	Files	Rated HIGH	Quality gate
requests	37	9	FAIL
Flask	83	10	FAIL
Click	91	20	FAIL

Two honest takeaways:

The ranking is stable. Changing the weights hardly reorders the files (Spearman correlation of at least 0.98), although up to 20% of files change label in the worst case.
The score follows file size closely. Lines of code correlate with the risk score at about 0.90 to 0.93, and the quality gate fails all three well-maintained libraries. So the gate is probably too strict, and the score should be read as a guide to where to look, not as a verdict.

You can repeat these checks yourself:

bash
python3 -m scripts.sensitivity path/to/project
python3 -m scripts.size_check path/to/project
Project structure
src/analyzer/        parser, metrics, smell detectors, analyser
src/ml/              training, cross-validation, risk score, quality gate, saved models
src/app/             Flask dashboard and charts
src/pipeline.py      one function that runs everything
src/recommendations.py   refactoring advice
src/config.py        weights, caps and thresholds
scripts/             sensitivity and size-bias experiments
tests/               pytest tests
data/raw/            training datasets
sample_projects/     clean and messy example code
Known limitations

I would rather be upfront about these:

The models detect only two smells, and size features (SLOC, LOC, LLOC) drive most of their decisions.
All training data comes from four libraries (SciPy, Matplotlib, Django and NumPy), so behaviour on very different code is untested.
The score estimates how likely smells are now. It does not forecast future problems.
The weights, thresholds and detector rules have not been validated against labelled data.
Analysis is one file at a time, so it cannot see problems between files, such as coupling or duplication across files.
The test files are treated like any other code, which can inflate their risk.
The dashboard uses Flask's development server and has no authentication, so it is for local use only.
Status

The core tool is finished and tested. Not done yet: a comparison against SonarQube, and a validation of the risk score against labelled data.

Acknowledgements and licence

Thanks to my supervisor, Mr Pawan K.C, for his guidance. The training data is by Sandouka and Aljamaan (2023); please cite them if you reuse it.

Licence: not yet chosen. Add a LICENSE file before sharing this publicly.

Author: Samir Pun, University of Bedfordshire, 2026.