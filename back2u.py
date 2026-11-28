
import csv
import os
from datetime import datetime

# ==========================================
# Back2U - Campus Lost and Found System
# Data storage: One CSV file
# ==========================================

FILE_NAME = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "back2u_items.csv"
)

FIELDS = [
    "id",
    "report_type",
    "item_name",
    "category",
    "location",
    "date",
    "description",
    "status"
]

VALID_STATUSES = ["Open", "Claimed", "Returned"]


# 1. Create the CSV file automatically
def setup_database():
    if not os.path.exists(FILE_NAME):
        with open(
            FILE_NAME, "w", newline="", encoding="utf-8-sig"
        ) as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()


# 2. Read all item records
def load_items():
    setup_database()

    with open(
        FILE_NAME, "r", newline="", encoding="utf-8-sig"
    ) as file:
        reader = csv.DictReader(file)

        if reader.fieldnames != FIELDS:
            raise ValueError(
                "CSV columns do not match the expected format."
            )

        return list(reader)


# 3. Save all item records to the same CSV file
def save_items(items):
    with open(
        FILE_NAME, "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(items)


# 4. Generate the next unique report ID
def generate_id(items):
    ids = []

    for item in items:
        try:
            ids.append(int(item["id"]))
        except (ValueError, KeyError):
            continue

    return max(ids, default=0) + 1


# 5. Get non-empty text from the user
def get_required_input(prompt):
    while True:
        value = input(prompt).strip()

        if value:
            return value

        print("This field cannot be empty. Please try again.")


# 6. Validate a date
def get_valid_date():
    while True:
        date_text = input(
            "Enter date (DD-MM-YYYY): "
        ).strip()

        try:
            datetime.strptime(date_text, "%d-%m-%Y")
            return date_text
        except ValueError:
            print("Invalid date. Please use DD-MM-YYYY.")


# 7. Report a lost or found item
def report_item(report_type):
    items = load_items()

    print(f"\n--- Report {report_type} Item ---")

    item_name = get_required_input("Item name: ")
    category = get_required_input("Category: ")
    location = get_required_input("Campus location: ")
    date = get_valid_date()
    description = get_required_input("Description: ")

    new_item = {
        "id": str(generate_id(items)),
        "report_type": report_type,
        "item_name": item_name,
        "category": category,
        "location": location,
        "date": date,
        "description": description,
        "status": "Open"
    }

    items.append(new_item)
    save_items(items)

    print("\nReport saved successfully!")
    print("Your report ID is:", new_item["id"])


# 8. Display one record
def display_item(item):
    print("-" * 45)
    print("Report ID:", item["id"])
    print("Type:", item["report_type"])
    print("Item:", item["item_name"])
    print("Category:", item["category"])
    print("Location:", item["location"])
    print("Date:", item["date"])
    print("Description:", item["description"])
    print("Status:", item["status"])


# 9. View all records
def view_all_items():
    items = load_items()

    if not items:
        print("\nNo item reports are available yet.")
        return

    print("\n--- All Back2U Reports ---")

    for item in items:
        display_item(item)

    print("-" * 45)
    print("Total reports:", len(items))


# 10. Search records by keyword
def search_items():
    items = load_items()

    keyword = input(
        "\nEnter item name, category, location, "
        "or description to search: "
    ).strip().casefold()

    if not keyword:
        print("Please enter a search term.")
        return

    results = []

    for item in items:
        searchable_text = " ".join([
            item["item_name"],
            item["category"],
            item["location"],
            item["description"],
            item["report_type"],
            item["status"]
        ]).casefold()

        if keyword in searchable_text:
            results.append(item)

    if results:
        print(f"\nFound {len(results)} result(s).")

        for item in results:
            display_item(item)
    else:
        print("No matching records found.")


# 11. Compare descriptions using Jaccard similarity
def description_similarity(text1, text2):
    words1 = set(text1.casefold().split())
    words2 = set(text2.casefold().split())

    if not words1 or not words2:
        return 0

    common_words = words1.intersection(words2)
    all_words = words1.union(words2)

    return len(common_words) / len(all_words)


# 12. Calculate a match score out of 100
def calculate_match_score(lost, found):
    score = 0

    if (
        lost["item_name"].strip().casefold()
        == found["item_name"].strip().casefold()
    ):
        score += 40

    if (
        lost["category"].strip().casefold()
        == found["category"].strip().casefold()
    ):
        score += 25

    if (
        lost["location"].strip().casefold()
        == found["location"].strip().casefold()
    ):
        score += 20

    similarity = description_similarity(
        lost["description"],
        found["description"]
    )

    score += round(similarity * 15)

    return score


# 13. Find and rank possible lost/found matches
def find_matches():
    items = load_items()

    lost_items = [
        item for item in items
        if item["report_type"] == "Lost"
        and item["status"] == "Open"
    ]

    found_items = [
        item for item in items
        if item["report_type"] == "Found"
        and item["status"] == "Open"
    ]

    matches = []

    for lost in lost_items:
        for found in found_items:
            score = calculate_match_score(lost, found)

            # Only display matches scoring at least 25
            if score >= 25:
                matches.append((score, lost, found))

    # Sort highest score first
    matches.sort(key=lambda match: match[0], reverse=True)

    if not matches:
        print("\nNo possible matches found.")
        print("Try adding more lost and found reports.")
        return

    print("\n--- Possible Matches (Highest Score First) ---")

    for score, lost, found in matches:
        print(f"\nMatching score: {score}/100")

        print("\nLost report:")
        display_item(lost)

        print("\nFound report:")
        display_item(found)

    print(
        "\nImportant: A high score is only a suggestion. "
        "It does not confirm ownership."
    )


# 14. Update a report's status
def update_status():
    items = load_items()

    if not items:
        print("\nNo reports available to update.")
        return

    report_id = input(
        "\nEnter the report ID to update: "
    ).strip()

    selected_item = None

    for item in items:
        if item["id"] == report_id:
            selected_item = item
            break

    if selected_item is None:
        print("Report ID not found.")
        return

    display_item(selected_item)

    print("\nAvailable statuses:")

    for number, status in enumerate(VALID_STATUSES, start=1):
        print(f"{number}. {status}")

    choice = input("Choose a new status: ").strip()

    if not choice.isdigit():
        print("Invalid choice. Enter 1, 2, or 3.")
        return

    choice_number = int(choice)

    if choice_number < 1 or choice_number > len(VALID_STATUSES):
        print("Invalid choice. Enter 1, 2, or 3.")
        return

    new_status = VALID_STATUSES[choice_number - 1]
    selected_item["status"] = new_status

    save_items(items)

    print("Status updated to:", new_status)


# 15. Show project statistics
def show_statistics():
    items = load_items()

    total = len(items)

    lost_count = sum(
        1 for item in items
        if item["report_type"] == "Lost"
    )

    found_count = sum(
        1 for item in items
        if item["report_type"] == "Found"
    )

    open_count = sum(
        1 for item in items
        if item["status"] == "Open"
    )

    claimed_count = sum(
        1 for item in items
        if item["status"] == "Claimed"
    )

    returned_count = sum(
        1 for item in items
        if item["status"] == "Returned"
    )

    print("\n--- Back2U Statistics ---")
    print("Total reports:", total)
    print("Lost reports:", lost_count)
    print("Found reports:", found_count)
    print("Open reports:", open_count)
    print("Claimed reports:", claimed_count)
    print("Returned reports:", returned_count)

    if total > 0:
        returned_percentage = returned_count / total * 100

        print(
            "Returned reports as a percentage of all reports:",
            round(returned_percentage, 2), "%"
        )


# 16. Main menu
def main():
    setup_database()

    while True:
        print("\n" + "=" * 45)
        print("       Back2U Campus Lost and Found")
        print("=" * 45)
        print("1. Report Lost Item")
        print("2. Report Found Item")
        print("3. Search Items")
        print("4. Find Possible Matches")
        print("5. Update Item Status")
        print("6. View Statistics")
        print("7. View All Reports")
        print("8. Exit")

        choice = input("Enter your choice (1-8): ").strip()

        try:
            if choice == "1":
                report_item("Lost")

            elif choice == "2":
                report_item("Found")

            elif choice == "3":
                search_items()

            elif choice == "4":
                find_matches()

            elif choice == "5":
                update_status()

            elif choice == "6":
                show_statistics()

            elif choice == "7":
                view_all_items()

            elif choice == "8":
                print("Thank you for using Back2U!")
                break

            else:
                print("Invalid choice. Please enter a number from 1 to 8.")

        except (OSError, csv.Error, ValueError) as error:
            print("An error occurred:", error)
            print("Please check the CSV file and try again.")


if __name__ == "__main__":
    main()
