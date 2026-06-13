import os
import json
from dotenv import load_dotenv
from coros_data_extractor.data import CorosDataExtractor

# Load credentials from .env file
load_dotenv()

email = os.environ.get("COROS_EMAIL")
password = os.environ.get("COROS_PASSWORD")

if not email or not password:
    raise ValueError("Missing COROS_EMAIL or COROS_PASSWORD in your .env file.")

# Initialize and authenticate
extractor = CorosDataExtractor()
extractor.login(email, password)

# Pull all activity data
print("Fetching activities from COROS Training Hub...")
extractor.extract_data()

# Save to JSON
extractor.to_json("activities.json")
print("Data saved to JSON file.")

# Also print a summary of the most recent activities
activities = extractor.activities  # TrainActivities object (iterable of TrainActivity)

if activities and activities.root:
    print(f"\nTotal activities found: {len(activities.root)}")
    print("\n--- Most Recent Activities ---")
    for activity in activities[:5]:  # show 5 most recent
        summary = activity.summary
        print(f"  Name:     {summary.name}")
        print(f"  Sport:    {summary.sportType}")
        print(f"  Date:     {summary.startTimestamp}")
        print(f"  Duration: {summary.totalTime}s")
        print(f"  Distance: {summary.distance}m")
        print()
else:
    print("No activity data returned. Check your credentials or try again.")
    