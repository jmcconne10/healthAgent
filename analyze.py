import json
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), "activities.json")


def load_activities(filepath=DATA_FILE):
    """Load activities from the local JSON file."""
    if not os.path.exists(filepath):
        print(f"Error: {filepath} not found.")
        print("Run corosFetch.py first to download your data:")
        print("  ./venv/bin/python corosFetch.py")
        return None

    with open(filepath, "r") as f:
        data = json.load(f)

    # data is a list of activity dicts (each with summary, data, laps)
    return data


def print_summary(activities):
    """Print a summary of the most recent activities."""
    print(f"\nTotal activities found: {len(activities)}")
    print("\n--- Most Recent Activities ---")
    for activity in activities[:5]:
        summary = activity["summary"]
        print(f"  Name:     {summary['name']}")
        print(f"  Sport:    {summary['sportType']}")
        print(f"  Date:     {summary['startTimestamp']}")
        print(f"  Duration: {summary['totalTime']}s")
        print(f"  Distance: {summary['distance']}m")
        print()


if __name__ == "__main__":
    activities = load_activities()
    if activities:
        print_summary(activities)
