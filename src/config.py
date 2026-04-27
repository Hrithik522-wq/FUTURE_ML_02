import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "customer_support_tickets.csv")
MODELS_DIR = os.path.join(BASE_DIR, "models")
METRICS_PATH = os.path.join(BASE_DIR, "models", "metrics.json")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

RANDOM_STATE = 42
TEST_SIZE = 0.2
MAX_FEATURES = 8000
CV_FOLDS = 3
