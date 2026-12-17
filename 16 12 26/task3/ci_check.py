
import re
import sys
from pathlib import Path

# Minimum required accuracy
MIN_ACCURACY = 85.0

# Locate the saved evaluation report
BASE_DIR = Path(__file__).resolve().parent
RESULTS_FILE = BASE_DIR / "evaluation_results.txt"

def check_accuracy():
    if not RESULTS_FILE.exists():
        print("ERROR: Evaluation results file not found.")
        sys.exit(1)

    content = RESULTS_FILE.read_text(encoding="utf-8")

    # Extract V2 accuracy
    match = re.search(
        r"V2 Accuracy:\s*([\d.]+)%",
        content
    )

    if not match:
        print("ERROR: V2 accuracy not found.")
        sys.exit(1)

    accuracy = float(match.group(1))

    print("========== CI PROMPT QUALITY CHECK ==========")
    print(f"V2 Accuracy: {accuracy:.2f}%")
    print(f"Minimum Required: {MIN_ACCURACY:.2f}%")

    if accuracy >= MIN_ACCURACY:
        print("PASS: Prompt quality meets the required threshold.")
        sys.exit(0)
    else:
        print("FAIL: Prompt accuracy is below the required threshold.")
        sys.exit(1)


if __name__ == "__main__":
    check_accuracy()
