import argparse
import csv

from shelf_model import classify

FIELDS = {"product", "shelf", "recorded_count", "minimum"}
OPTIONS = {
    "verify data": ("verify data", "refer to lead"),
    "routine replenishment": ("routine replenishment", "refer to lead"),
    "physical count": ("physical count", "stock found", "refer to lead"),
    "no empty-shelf action": ("no empty-shelf action", "refer to lead"),
}


def evaluate(record):
    return apply_policy(record, classify(record["shelf"]))


def apply_policy(record, shelf):
    if shelf is None:
        return "verify data", "Shelf note is unclear. Confirm whether the shelf is empty."
    try:
        count = int(record["recorded_count"])
        minimum = int(record["minimum"])
    except ValueError:
        return "verify data", "Recorded count and minimum must be whole numbers."

    if (not record["product"].strip()
            or count < 0 or minimum < 0):
        return "verify data", "Check the product and quantities."
    if shelf == "stock visible":
        return "no empty-shelf action", "Stock is visible on the shelf."
    if count < minimum:
        return "routine replenishment", f"Empty shelf and recorded count {count} is below {minimum}."
    return "physical count", f"Empty shelf and recorded count {count} meets or exceeds {minimum}."


def main():
    parser = argparse.ArgumentParser(description="Review grocery shelf exceptions.")
    parser.add_argument("records", help="CSV containing product, shelf, recorded_count, and minimum")
    parser.add_argument("--review", metavar="OUTPUT_CSV", help="Record reviewer decisions in a new CSV")
    args = parser.parse_args()

    try:
        with open(args.records, newline="", encoding="utf-8-sig") as source:
            reader = csv.DictReader(source, restval="")
            if not FIELDS.issubset(reader.fieldnames or ()):
                parser.error("CSV needs the columns product, shelf, recorded_count, and minimum")
            records = [{field: row[field] for field in reader.fieldnames if field in FIELDS}
                       for row in reader]
        decisions = []
        for record in records:
            shelf = classify(record["shelf"])
            recommendation, rationale = apply_policy(record, shelf)
            print(f"{record['product'] or '(missing product)'} | {recommendation} | {rationale}")
            print(f"  Shelf note {record['shelf']!r}. Model interpretation: {shelf or 'unclear'}.")
            if args.review:
                options = OPTIONS[recommendation]
                for index, action in enumerate(options, start=1):
                    print(f"  {index}. {action}")
                allowed = {str(index): action for index, action in enumerate(options, start=1)}
                choice = input("Choose a number or press Enter for the recommendation: ").strip()
                while choice and choice not in allowed:
                    choice = input("Choose a listed number or press Enter: ").strip()
                decisions.append({**record, "interpreted_shelf": shelf or "unclear",
                                  "recommendation": recommendation,
                                  "rationale": rationale, "decision": allowed.get(choice, recommendation)})
        if args.review:
            columns = ["product", "shelf", "recorded_count", "minimum",
                       "interpreted_shelf", "recommendation", "rationale", "decision"]
            with open(args.review, "x", newline="", encoding="utf-8") as output:
                writer = csv.DictWriter(output, fieldnames=columns)
                writer.writeheader()
                writer.writerows(decisions)
            print(f"Review saved to {args.review}")
    except (OSError, EOFError, csv.Error) as error:
        parser.exit(1, f"SmartStock: {error}\n")


if __name__ == "__main__":
    main()
