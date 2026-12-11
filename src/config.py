


RISK_WEIGHTS = {
    "smell_count": 0.35,        # my four rule-based detectors
    "model_probability": 0.25,  # two Random Forest models
    "maintainability": 0.25,    # (100 - maintainability index) / 100
    "complexity": 0.15,         #  cyclomatic complexity / 
}


SMELL_COUNT_CAP = 10
COMPLEXITY_CAP = 20

LOW_MAX = 0.33

MEDIUM_MAX = 0.66

MAX_HIGH_RISK_FILES = 0     
MAX_ELEVATED_RATIO = 0.5    
MAX_AVERAGE_SCORE = 0.5     