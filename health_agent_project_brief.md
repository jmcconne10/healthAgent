# Personal Health & Fitness Agentic AI — Project Brief

## Project Goal

Build a personalized, agentic AI health and fitness assistant that ingests data from multiple sources, learns patterns specific to the user, and provides intelligent, actionable feedback to help the user lose weight, get stronger, and improve overall health. This is a personal-use project, not a multi-user SaaS product.

---

## Core Philosophy

Generic fitness apps provide generic advice. This system should be deeply personal — it learns the user's patterns, responses to exercise, dietary habits, and subjective feedback over time and provides insights tailored specifically to them. The goal is a system that gets smarter the longer it is used.

---

## Data Inputs

### 1. COROS PACE 2 Watch (Primary Activity Data)
- The user wears a COROS PACE 2 smartwatch
- Data to pull: workouts/activities (type, duration, distance, heart rate), daily activity summaries, sleep metrics, HRV, VO2max, training load
- **Approach:** Use the unofficial COROS Training Hub API via the Python library `coros_data_extractor` (https://github.com/gandroz/coros_data_extractor)
- Credentials should be loaded from a `.env` file using `python-dotenv`
- **Important caveat:** This is an unofficial API that could break if COROS changes their backend. Build defensively with error handling.

### 2. User Voice/Text Logs (Subjective Input)
- The user will provide natural language input such as:
  - Daily weight: *"This morning I weigh 185 lbs"*
  - Meals: *"I had eggs and toast for breakfast, a salad for lunch"*
  - Workout feedback: *"That run felt harder than usual today"*
  - General wellbeing: *"Feeling good today"* or *"Low energy, didn't sleep well"*
- These logs should be parsed and stored with timestamps alongside the objective wearable data

### 3. Manual Entries (Future)
- Food logging with calorie/macro tracking
- Explicit goal updates

---

## Key Features

### Data Aggregation & Storage
- Pull COROS activity data on a scheduled basis (e.g., daily sync)
- Store structured data in a local database (SQLite is fine to start, can migrate later)
- Log subjective user input with timestamps
- Link subjective feedback to corresponding workout/day records

### Agentic AI Layer
- Use an LLM (Claude API recommended, model: `claude-sonnet-4-6`) as the reasoning engine
- The agent should analyze combined data (objective + subjective) to:
  - Identify trends (e.g., performance improving, sleep affecting workouts)
  - Flag anomalies (e.g., elevated resting HR, drop in HRV)
  - Suggest adjustments to diet, exercise, or recovery
  - Track progress toward user-defined goals
- The agent should maintain context over time — not just react to individual data points

### Personalization
- The system should learn what is normal for *this specific user*
- Track correlations: e.g., does poor sleep predict harder-feeling workouts? Does higher calorie intake correlate with better performance?
- Over time, build a personalized baseline rather than relying on population averages

### User Interaction
- Simple interface for the user to:
  - Log voice/text inputs
  - Ask questions like *"How has my training load trended this month?"* or *"Am I recovering well?"*
  - Get proactive daily summaries or insights
- Start simple (CLI or basic web UI), can be expanded later

---

## Concepts to Be Aware Of

### Epigenetics & Muscle Memory
- Research shows exercise causes epigenetic changes in muscle cells that help the body respond better to future training — the system should understand that historical fitness context matters and not just look at recent data in isolation.

### Autophagy
- The user is interested in fasting-related health benefits (autophagy). The system could optionally track fasting windows and flag when the user has been in a likely fasted state long enough to trigger cellular cleanup benefits (generally 16–24+ hours).

---

## Tech Stack (Suggested Starting Point)

| Component | Technology |
|---|---|
| Language | Python 3.11+ |
| COROS Data | `coros_data_extractor` (unofficial API) |
| Env/Config | `python-dotenv` (.env file for credentials) |
| Database | SQLite (via `sqlite3` or `SQLAlchemy`) |
| AI Reasoning | Anthropic Claude API (`claude-sonnet-4-6`) |
| Scheduling | `schedule` or `cron` for periodic data sync |
| UI (Phase 1) | CLI or simple Flask/FastAPI web interface |

---

## Project Structure (Suggested)

```
health-agent/
├── .env                  # COROS_EMAIL, COROS_PASSWORD, ANTHROPIC_API_KEY
├── .env.example
├── README.md
├── requirements.txt
├── data/
│   └── health.db         # SQLite database
├── coros/
│   └── sync.py           # Pulls and stores COROS activity data
├── logs/
│   └── user_log.py       # Handles user text/voice input logging
├── agent/
│   └── coach.py          # LLM-based reasoning and feedback engine
├── models/
│   └── schema.py         # Database models (activities, logs, goals)
└── main.py               # Entry point / CLI interface
```

---

## Phase 1 Deliverable (MVP)

1. Successfully authenticate and pull recent activities from COROS API
2. Store activity data in a local SQLite database
3. Accept user text input (weight, meals, subjective feelings) and store with timestamps
4. Send combined recent data to Claude API and return a daily summary or insight
5. Simple CLI to interact with the system

---

## Future Enhancements (Out of Scope for Now)

- Voice input via microphone (speech-to-text)
- Integration with Apple Health or Google Fit
- Food photo recognition for meal logging
- Mobile app front-end
- Stanford Spezi/CardinalKit integration for HealthKit data on iOS
- Push notifications or daily digest emails
- Visualization dashboard (charts of weight, HRV, training load over time)

---

## Notes & Constraints

- This is a **personal-use** project — no multi-user auth required initially
- The COROS API is unofficial — build with try/except and graceful degradation if it fails
- Logging into COROS via the API will log the user out of the COROS **web app** (mobile app is unaffected)
- Keep credentials out of source code — always use `.env`
- The user is technically experienced (IT/platform engineering background) and comfortable with Python, CLIs, and agentic AI tooling
