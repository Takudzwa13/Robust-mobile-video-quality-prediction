import csv
import math
import random
from collections import Counter
from pathlib import Path


# Project files
PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

DATA_FILE = (
    PROCESSED_DIR / "model_ready_next_bitrate.csv"
)


def calculate_results(actual_values, predicted_values, levels):
    """Calculate simple prediction results."""

    correct = 0
    close_predictions = 0
    absolute_errors = []
    squared_errors = []

    level_positions = {}

    for position, bitrate in enumerate(levels):
        level_positions[bitrate] = position

    for actual, predicted in zip(
        actual_values,
        predicted_values,
    ):
        actual = round(actual, 3)
        predicted = round(predicted, 3)

        if actual == predicted:
            correct += 1

        actual_position = level_positions.get(actual)
        predicted_position = level_positions.get(predicted)

        if (
            actual_position is not None
            and predicted_position is not None
        ):
            difference = abs(
                actual_position - predicted_position
            )

            if difference <= 1:
                close_predictions += 1

        error = actual - predicted

        absolute_errors.append(abs(error))
        squared_errors.append(error ** 2)

    total = len(actual_values)

    accuracy = correct / total * 100
    close_accuracy = close_predictions / total * 100
    mae = sum(absolute_errors) / total
    rmse = math.sqrt(
        sum(squared_errors) / total
    )

    return {
        "accuracy": accuracy,
        "close_accuracy": close_accuracy,
        "mae": mae,
        "rmse": rmse,
    }


def print_results(title, results):
    """Print the results clearly."""

    print(title)
    print("-" * 70)

    print(
        f"Exact accuracy: "
        f"{results['accuracy']:.2f}%"
    )

    print(
        f"Within one bitrate level: "
        f"{results['close_accuracy']:.2f}%"
    )

    print(
        f"Mean absolute error: "
        f"{results['mae']:.2f} kbps"
    )

    print(
        f"Root mean squared error: "
        f"{results['rmse']:.2f} kbps"
    )

    print()


if not DATA_FILE.exists():
    raise FileNotFoundError(
        "The model-ready dataset was not found. "
        "Run prepare_model_dataset.py first."
    )


# Load the dataset
rows = []

with DATA_FILE.open(
    "r",
    encoding="utf-8",
    newline="",
) as file:

    reader = csv.DictReader(file)

    for row in reader:
        rows.append(row)


print("=" * 70)
print("SIMPLE BASELINE EVALUATION")
print("=" * 70)

print(f"Total rows: {len(rows)}")


# Get all experiment names
experiment_keys = sorted(
    set(
        row["experiment_key"]
        for row in rows
    )
)

# Shuffle them in the same way every time
random.seed(42)
random.shuffle(experiment_keys)


# Use 20% of experiments for testing
test_count = int(
    len(experiment_keys) * 0.20
)

if test_count < 1:
    test_count = 1

test_experiments = set(
    experiment_keys[:test_count]
)

train_experiments = set(
    experiment_keys[test_count:]
)


# Separate training and testing rows
train_rows = []
test_rows = []

for row in rows:
    experiment_key = row["experiment_key"]

    if experiment_key in test_experiments:
        test_rows.append(row)
    else:
        train_rows.append(row)


print(
    f"Training experiments: "
    f"{len(train_experiments)}"
)

print(
    f"Testing experiments: "
    f"{len(test_experiments)}"
)

print(f"Training rows: {len(train_rows)}")
print(f"Testing rows: {len(test_rows)}")


# Find all available bitrate levels
bitrate_levels = set()

for row in rows:
    current_bitrate = round(
        float(row["current_bitrate_kbps"]),
        3,
    )

    next_bitrate = round(
        float(row["next_bitrate_kbps"]),
        3,
    )

    bitrate_levels.add(current_bitrate)
    bitrate_levels.add(next_bitrate)

bitrate_levels = sorted(bitrate_levels)


# Find the most common training target
training_targets = []

for row in train_rows:
    target = round(
        float(row["next_bitrate_kbps"]),
        3,
    )

    training_targets.append(target)

target_counts = Counter(training_targets)

most_common_bitrate = target_counts.most_common(1)[0][0]

print(
    f"Most common training bitrate: "
    f"{most_common_bitrate:.3f} kbps"
)

print()


# Collect the real test values
actual_values = []

for row in test_rows:
    actual_values.append(
        round(
            float(row["next_bitrate_kbps"]),
            3,
        )
    )


# Baseline 1: always predict the most common bitrate
majority_predictions = []

for row in test_rows:
    majority_predictions.append(
        most_common_bitrate
    )


# Baseline 2: predict that bitrate stays the same
same_bitrate_predictions = []

for row in test_rows:
    current_bitrate = round(
        float(row["current_bitrate_kbps"]),
        3,
    )

    same_bitrate_predictions.append(
        current_bitrate
    )


# Calculate the results
majority_results = calculate_results(
    actual_values,
    majority_predictions,
    bitrate_levels,
)

same_bitrate_results = calculate_results(
    actual_values,
    same_bitrate_predictions,
    bitrate_levels,
)


print_results(
    "BASELINE 1: MOST COMMON BITRATE",
    majority_results,
)

print_results(
    "BASELINE 2: CURRENT BITRATE",
    same_bitrate_results,
)


# Count how often the bitrate changes
same_count = 0
up_count = 0
down_count = 0

for row in test_rows:
    current_bitrate = float(
        row["current_bitrate_kbps"]
    )

    next_bitrate = float(
        row["next_bitrate_kbps"]
    )

    if next_bitrate == current_bitrate:
        same_count += 1

    elif next_bitrate > current_bitrate:
        up_count += 1

    else:
        down_count += 1


test_total = len(test_rows)

print("BITRATE CHANGES IN TEST DATA")
print("-" * 70)

print(
    f"Stayed the same: {same_count} "
    f"({same_count / test_total * 100:.2f}%)"
)

print(
    f"Increased: {up_count} "
    f"({up_count / test_total * 100:.2f}%)"
)

print(
    f"Decreased: {down_count} "
    f"({down_count / test_total * 100:.2f}%)"
)

print()
print("Baseline evaluation completed.")