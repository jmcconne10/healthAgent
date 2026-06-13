# COROS Data Extraction Dictionary

This document describes the structure and fields in `activities.json`, which is produced by running `corosFetch.py` against the COROS Training Hub API.

## Overview

- **Format**: JSON array of activity objects
- **Current count**: 200 activities
- **Date range**: January 2023 – June 2026
- **Source**: [gandroz/coros_data_extractor](https://github.com/gandroz/coros_data_extractor)

---

## Top-Level Structure

```json
[
  {
    "summary": { ... },
    "data": { ... },
    "laps": [ ... ]
  },
  ...
]
```

Each activity has three sections:

| Section     | Description                                      |
|-------------|--------------------------------------------------|
| `summary`   | Aggregate stats for the activity                 |
| `data`      | Second-by-second time series (HR, cadence, etc.) |
| `laps`      | Per-lap/split breakdowns (running activities only)|

---

## Sport Types

| Code | Activity         | Count |
|------|------------------|-------|
| 100  | Running          | 81    |
| 104  | Hiking           | 1     |
| 200  | Road Cycling     | 26    |
| 204  | Mountain Biking  | 28    |
| 300  | Pool Swimming    | 29    |
| 900  | Walking          | 35    |

---

## Summary Fields

> **Unit conventions**: Most raw values use COROS internal units. Conversion factors are noted below.

| Field                  | Type    | Unit / Description                                                        | Conversion                       |
|------------------------|---------|---------------------------------------------------------------------------|----------------------------------|
| `name`                 | string  | User-assigned activity name (e.g. "Triana Run")                           | —                                |
| `sportType`            | int     | Activity type code (see Sport Types table)                                | —                                |
| `startTimestamp`       | string  | ISO-8601 datetime when the activity started                               | —                                |
| `endTimestamp`         | string  | ISO-8601 datetime when the activity ended                                 | —                                |
| `totalTime`            | int     | Total elapsed time in **centiseconds** (1/100s)                           | ÷ 100 → seconds, ÷ 6000 → min   |
| `workoutTime`          | int     | Active workout time in **centiseconds**                                   | ÷ 100 → seconds                  |
| `distance`             | int     | Total distance in **centimeters**                                         | ÷ 100 → meters, ÷ 100000 → km   |
| `calories`             | int     | Calories burned in **millicalories** (1/1000 kcal)                        | ÷ 1000 → kcal                    |
| `avgHr`                | int     | Average heart rate in **bpm**                                             | —                                |
| `maxHr`                | int     | Maximum heart rate in **bpm**                                             | —                                |
| `avgCadence`           | int     | Average cadence in **steps/min** (running) or **strokes/min** (swimming). 0 for cycling. | —              |
| `maxCadence`           | int     | Maximum cadence. 0 for cycling.                                           | —                                |
| `avgSpeed`             | float   | Average speed (COROS internal unit, sport-dependent)                      | See notes below                  |
| `avgMoveSpeed`         | int     | Average moving pace/speed (COROS internal unit)                           | See notes below                  |
| `maxSpeed`             | int     | Maximum speed (COROS internal unit)                                       | See notes below                  |
| `adjustedPace`         | int     | Adjusted pace in **seconds per kilometer** (running only, 0 for other sports) | e.g. 431 = 7:11/km          |
| `avgPace`              | int     | Average pace (often 0 — use `adjustedPace` instead)                       | —                                |
| `avgStepLen`           | int     | Average step/stride length in **centimeters**. 0 for cycling/swimming.    | ÷ 100 → meters                  |
| `avgRunningEf`         | int     | Average running efficiency (running only)                                 | —                                |
| `aerobicEffect`        | float   | Aerobic Training Effect score (0.0–5.0)                                   | —                                |
| `aerobicEffectState`   | int     | Aerobic effect level (0–4)                                                | See Training Effect table        |
| `anaerobicEffect`      | float   | Anaerobic Training Effect score (0.0–5.0)                                 | —                                |
| `anaerobicEffectState` | int     | Anaerobic effect level (0–5)                                              | See Training Effect table        |
| `currentVo2Max`        | int     | Estimated VO2 Max at time of activity (running/walking only, 0 otherwise) | —                                |
| `trainingLoad`         | int     | Training load score for the activity                                      | —                                |
| `trainType`            | int     | Training intensity classification (0–6)                                   | See Training Type table          |
| `sportMode`            | int     | Sport mode flag (0 = standard, 1 = pool swim)                             | —                                |
| `deviceSportMode`      | int     | Device-specific sport mode (mirrors `sportMode`)                          | —                                |

### Training Effect States

| Value | Level         |
|-------|---------------|
| 0     | None          |
| 1     | Minor         |
| 2     | Maintaining   |
| 3     | Improving     |
| 4     | Highly Improving |
| 5     | Overreaching  |

### Training Type (trainType)

| Value | Likely Meaning       | Count |
|-------|----------------------|-------|
| 0     | No classification    | 26    |
| 1     | Easy / Recovery      | 21    |
| 2     | Base / Aerobic       | 30    |
| 3     | Tempo                | 13    |
| 4     | Threshold / Hard     | 74    |
| 5     | Interval / VO2 Max   | 15    |
| 6     | Speed / Anaerobic    | 21    |

---

## Data (Time Series)

The `data` object contains second-by-second recordings for the activity. All arrays are the same length (one entry per second of elapsed time).

| Field        | Type       | Unit / Description                                               |
|--------------|------------|------------------------------------------------------------------|
| `timestamp`  | int[]      | Absolute timestamp in **centiseconds** (epoch-based, ÷100 → seconds) |
| `heart`      | int[]      | Heart rate in **bpm** at each second                             |
| `cadence`    | int[]      | Cadence at each second (steps/min or strokes/min)                |
| `distance`   | int[]      | **Cumulative** distance in **centimeters** from start            |
| `heartLevel` | int[]      | Heart rate zone classification at each second                    |

### Heart Rate Zones (heartLevel)

| Value | Zone          |
|-------|---------------|
| 0     | Rest / Zone 1 |
| 1     | Zone 2 (Easy) |
| 2     | Zone 3 (Aerobic) |
| 3     | Zone 4 (Threshold) |

### Time Series Details

- **Sampling rate**: 1 Hz (one data point per second)
- **Timestamp intervals**: Exactly 100 centiseconds apart (= 1 second)
- **Typical array lengths**: 1,500–8,000+ entries depending on activity duration
- **Distance is cumulative**: The last non-zero value approximates the total distance

---

## Laps

Lap data is only populated for **running activities** (sportType 100). All other sport types have an empty `laps` array.

| Field            | Type   | Unit / Description                                         |
|------------------|--------|------------------------------------------------------------|
| `lapIndex`       | int    | Lap number (1-indexed)                                     |
| `rowIndex`       | int    | Row index in the lap table                                 |
| `setIndex`       | int    | Set index (always 0 in current data)                       |
| `startTimestamp`  | string | ISO-8601 datetime when the lap started                    |
| `endTimestamp`    | string | ISO-8601 datetime when the lap ended                      |
| `distance`       | int    | Lap distance in **centimeters**                            |
| `totalDistance`   | int    | Cumulative distance through this lap in **centimeters**    |
| `avgHr`          | int    | Average heart rate for the lap in **bpm**                  |
| `avgCadence`     | int    | Average cadence for the lap in **steps/min**               |
| `avgMoveSpeed`   | int    | Average moving pace for the lap (COROS internal unit)      |
| `avgPace`        | float  | Average pace for the lap in **seconds per kilometer**      |
| `avgPower`       | int    | Average running power for the lap in **watts**             |
| `avgSpeedV2`     | float  | Average speed v2 (COROS internal unit)                     |
| `avgStrideLength` | int   | Average stride length for the lap in **centimeters**       |
| `calories`       | int    | Calories burned during the lap in **millicalories**        |

---

## Quick Conversion Reference

| Raw Field      | Operation        | Result              |
|----------------|------------------|---------------------|
| `totalTime`    | ÷ 100            | seconds             |
| `totalTime`    | ÷ 6000           | minutes             |
| `distance`     | ÷ 100            | meters              |
| `distance`     | ÷ 100000         | kilometers          |
| `calories`     | ÷ 1000           | kcal                |
| `adjustedPace` | min = val÷60, sec = val%60 | MM:SS per km |
| `avgStepLen`   | ÷ 100            | meters              |
| `timestamp[]`  | ÷ 100            | seconds (epoch)     |
| `distance[]`   | ÷ 100            | cumulative meters   |

---

## daily_metrics.json Data Dictionary

This document describes the structure and fields in `daily_metrics.json`, which is produced by running `corosFetch.py` against the COROS Training Hub API. It stores historical daily fitness and recovery data.

- **Format**: JSON array of day objects
- **Date range**: Trailing 90 days of sync window, incrementally merged to build a complete history
- **Primary key**: `happenDay`

### Daily Metrics Fields

| Field | Type | Description |
|---|---|---|
| `happenDay` | int | Date of metrics in `YYYYMMDD` format (e.g. `20260526`) |
| `timestamp` | int | Unix epoch timestamp for the day (seconds) |
| `rhr` | int | Daily resting heart rate (bpm) |
| `avgSleepHrv` | int | Average RMSSD HRV during sleep (ms) |
| `sleepHrvBase` | int | HRV baseline (ms) |
| `lthr` | int | Lactate Threshold Heart Rate (bpm) |
| `ltsp` | int | Lactate Threshold Speed/Pace in seconds per km (e.g., 335 = 5:35/km) |
| `vo2max` | int | VO2 Max estimate |
| `ati` | float | Acute Training Load (ATL) - representing short-term fatigue |
| `cti` | float | Chronic Training Load (CTL) - representing long-term fitness (load capacity) |
| `tib` | float | Training Intensity Balance (TSB) - difference between CTL and ATL (fatigue vs fitness balance) |
| `trainingLoad` | int | Daily training load total |
| `performance` | int | Daily training performance index (compared to baseline) |
| `recomendTlMin` | float | Recommended daily training load lower limit |
| `recomendTlMax` | float | Recommended daily training load upper limit |
| `staminaLevel` | float | Current stamina level |
| `staminaLevel7d` | float | 7-day trailing average stamina level |
| `tiredRate` | float | Fatigue rating |
| `tiredRateNew` | float | Alternate fatigue rating metric |
| `tiredRateStateNew` | int | Fatigue rating zone classification |
| `trainingLoadRatio` | float | Acute-to-chronic training load ratio (ACWR) |
| `trainingLoadRatioState`| int | ACWR safety zone status |

---

## evolab_summary.json Data Dictionary

This document describes the structure and fields in `evolab_summary.json`, which is produced by running `corosFetch.py`. It holds overall training status, zones, and historical fitness stats.

- **Format**: JSON object containing dictionaries and lists

### Key Sections

#### `sportDataSummary`
High-level status of the EvoLab training model.

| Field | Type | Description |
|---|---|---|
| `count` | int | Total workouts tracked by the model |
| `modelValidState` | bool | Whether the EvoLab model has been fully calibrated and is currently valid |
| `userFirstViewTimestamp`| int | Unix timestamp of user's first view of training hub |

#### `sportStatistic`
Lifetime/summary statistics grouped by sport type.

| Field | Type | Description |
|---|---|---|
| `sportType` | int | Sport code: `100` (Running), `200` (Road Cycling), `65535` (Overall total) |
| `avgHeartRate` | int | Average heart rate across workouts (bpm) |
| `avgPace` | int | Average pace in seconds per km (running only) |
| `avgSpeed` | float | Average speed in km/h (cycling only) |
| `count` | int | Workout count |
| `distance` | float | Cumulative distance (meters) |
| `duration` | int | Cumulative duration (seconds) |
| `trainingLoad` | int | Cumulative training load score |

#### `summaryInfo`
Detailed zone limits and recommended loads.

| Field | Type | Description |
|---|---|---|
| `recomendTlInDays` | int | Recommended training load in days |
| `tlAreaList` | array | Training load zone thresholds |
| `hrTlAreaList` | array | Heart rate zone thresholds mapped to training load |

---

## sleep.json Data Dictionary

This document describes the structure and fields in `sleep.json`, which is populated when the user runs `corosFetch.py` with the optional `--sleep` flag.

- **Format**: JSON array of sleep objects sorted by date
- **Primary key**: `date`

### Sleep Stage Fields

| Field | Type | Description |
|---|---|---|
| `date` | string | Sleep date in `YYYYMMDD` format (represents the night starting sleep) |
| `total_duration_minutes`| int | Total sleep duration in minutes |
| `avg_hr` | int | Average heart rate during sleep (bpm) |
| `min_hr` | int | Minimum heart rate during sleep (bpm) |
| `max_hr` | int | Maximum heart rate during sleep (bpm) |
| `quality_score` | int | Sleep quality/performance score (optional, 0–100 or null) |

#### `phases`
Sleep phase durations.

| Field | Type | Description |
|---|---|---|
| `deep_minutes` | int | Deep sleep duration in minutes |
| `light_minutes` | int | Light sleep duration in minutes |
| `rem_minutes` | int | REM sleep duration in minutes |
| `awake_minutes` | int | Time spent awake during the night (minutes) |
| `nap_minutes` | int | Daytime nap duration in minutes (if any) |
