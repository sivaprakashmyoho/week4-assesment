
import sys
from prompt_eval import run_eval

# Minimum required accuracy
MIN_ACCURACY = 85.0


def check_accuracy():
    print("========== CI PROMPT QUALITY CHECK ==========")
    print("Running fresh evaluation for Prompt V2...")

    try:
        results = run_eval("v2")
        accuracy = results["accuracy"]

        print("\n========== CI RESULTS ==========")
        print(f"V2 Accuracy: {accuracy:.2f}%")
        print(f"Minimum Required: {MIN_ACCURACY:.2f}%")

        if accuracy >= MIN_ACCURACY:
            print("PASS: Prompt quality meets the required threshold.")
            return 0

        print("FAIL: Prompt accuracy is below the required threshold.")
        return 1

    except Exception as error:
        print(f"ERROR: CI evaluation failed: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(check_accuracy())
