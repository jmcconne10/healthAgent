import os
import json
import time
import requests
import hashlib
import argparse
from datetime import datetime, timedelta
from dotenv import load_dotenv
from coros_data_extractor.data import CorosDataExtractor

# AES-128-CBC encryption helper for mobile login
def mobile_encrypt(plaintext, app_key):
    key = app_key.encode("ascii")
    data = plaintext.encode("utf-8")
    # Cyclic XOR encryption
    xored = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
    
    # PKCS7 padding
    pad_len = 16 - (len(xored) % 16)
    padded = xored + bytes([pad_len] * pad_len)
    
    # Try cryptography library first, fallback to pycryptodome
    try:
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        from cryptography.hazmat.backends import default_backend
        import base64
        cipher = Cipher(algorithms.AES(key), modes.CBC(b"weloop3_2015_03#"), backend=default_backend())
        encryptor = cipher.encryptor()
        ct = encryptor.update(padded) + encryptor.finalize()
        return base64.b64encode(ct).decode("ascii")
    except ImportError:
        try:
            from Crypto.Cipher import AES
            import base64
            cipher = AES.new(key, AES.MODE_CBC, b"weloop3_2015_03#")
            return base64.b64encode(cipher.encrypt(padded)).decode("ascii")
        except ImportError:
            raise ImportError(
                "Neither 'cryptography' nor 'pycryptodome' package is installed. "
                "Please run: pip install cryptography"
            )

def mobile_login(email, password, mobile_base):
    import random
    app_key = str(random.randint(1_000_000_000_000_000, 9_999_999_999_999_999))
    md5_pwd = hashlib.md5(password.encode()).hexdigest()
    
    payload = {
        "account": mobile_encrypt(email, app_key) + "\n",
        "accountType": 2,
        "appKey": app_key,
        "clientType": 1,
        "hasHrCalibrated": 0,
        "kbValidity": 0,
        "pwd": mobile_encrypt(md5_pwd, app_key) + "\n",
        "region": "310|Europe/Berlin|US",
        "skipValidation": False,
    }
    
    yfheader = json.dumps({
        "appVersion": 1125917087236096,
        "clientType": 1,
        "language": "en-US",
        "mobileName": "sdk_gphone64_arm64,google,Google",
        "releaseType": 1,
        "systemVersion": "13",
        "timezone": 4,
        "versionCode": "404080400",
    }, separators=(",", ":"))
    
    headers = {
        "content-type": "application/json",
        "accept-encoding": "gzip",
        "user-agent": "okhttp/4.12.0",
        "request-time": str(int(time.time() * 1000)),
        "yfheader": yfheader,
    }
    
    resp = requests.post(f"{mobile_base}/coros/user/login", json=payload, headers=headers, timeout=15)
    resp.raise_for_status()
    body = resp.json()
    if body.get("result") != "0000":
        raise ValueError(f"Mobile login error: {body.get('message', 'unknown error')}")
        
    return body["data"]["accessToken"], body["data"]["userId"]

def fetch_sleep(token, user_id, start_day, end_day, mobile_base):
    url = f"{mobile_base}/coros/data/statistic/daily"
    sleep_payload = {
        "allDeviceSleep": 1,
        "dataType": [5],
        "dataVersion": 0,
        "startTime": int(start_day),
        "endTime": int(end_day),
        "statisticType": 1,
    }
    
    headers = {
        "Content-Type": "application/json",
        "accesstoken": token,
        "User-Agent": "okhttp/4.12.0"
    }
    
    resp = requests.post(url, params={"accessToken": token}, json=sleep_payload, headers=headers, timeout=15)
    resp.raise_for_status()
    body = resp.json()
    if body.get("result") != "0000":
        raise ValueError(f"Mobile sleep API error: {body.get('message', 'unknown error')}")
        
    return body.get("data", {}).get("statisticData", {}).get("dayDataList", [])

def main():
    # Parse CLI arguments
    parser = argparse.ArgumentParser(description="Fetch workout and health metrics from COROS.")
    parser.add_argument("--sleep", action="store_true", help="Include sleep stages fetch (logs out phone app)")
    args = parser.parse_args()

    # Load credentials from .env file
    load_dotenv()

    email = os.environ.get("COROS_EMAIL")
    password = os.environ.get("COROS_PASSWORD")
    region = os.environ.get("COROS_REGION", "us").lower()

    if not email or not password:
        raise ValueError("Missing COROS_EMAIL or COROS_PASSWORD in your .env file.")

    # Determine regional base URLs
    if region == "eu":
        web_base = "https://teameuapi.coros.com"
        mobile_base = "https://apieu.coros.com"
    elif region == "asia":
        web_base = "https://teamcnapi.coros.com"
        mobile_base = "https://apicn.coros.com"
    else:
        web_base = "https://teamapi.coros.com"
        mobile_base = "https://apius.coros.com"

    # Initialize and authenticate Web client
    extractor = CorosDataExtractor()
    extractor.login(email, password)

    # 1. Pull workout/activity data
    print("Fetching activities from COROS Training Hub...")
    try:
        extractor.extract_data()
        extractor.to_json("activities.json")
        print(f"[+] Workout data saved to activities.json ({len(extractor.activities.root)} activities)")
    except Exception as e:
        print(f"[-] Error fetching workout data: {e}")

    # 2. Pull daily metrics (HRV, RHR, CTL/ATL, etc.)
    print("\nFetching daily metrics (HRV, RHR, Training Load)...")
    try:
        headers = {
            "accessToken": extractor.access_token,
            "accesstoken": extractor.access_token,
            "yfheader": json.dumps({"userId": str(extractor.user_id)}),
            "Accept": "application/json, text/plain, */*"
        }

        # Retrieve existing daily metrics if present
        existing_days = {}
        if os.path.exists("daily_metrics.json"):
            try:
                with open("daily_metrics.json", "r") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        for day in data:
                            existing_days[day["happenDay"]] = day
            except Exception as e:
                print(f"[*] Note: Could not parse existing daily_metrics.json, overwriting ({e})")

        # Fetch trailing 90 days to ensure recent history is updated
        end_date = datetime.now()
        start_date = end_date - timedelta(days=90)
        start_day = start_date.strftime("%Y%m%d")
        end_day = end_date.strftime("%Y%m%d")

        day_detail_url = f"{web_base}/analyse/dayDetail/query"
        params = {"startDay": start_day, "endDay": end_day}

        resp = requests.get(day_detail_url, params=params, headers=headers, timeout=15)
        resp.raise_for_status()
        res_json = resp.json()

        if res_json.get("result") == "0000" and "data" in res_json:
            day_list = res_json["data"].get("dayList", [])
            for day in day_list:
                existing_days[day["happenDay"]] = day
            
            # Sort and write back
            sorted_days = [existing_days[k] for k in sorted(existing_days.keys())]
            with open("daily_metrics.json", "w") as f:
                json.dump(sorted_days, f, indent=2)
            print(f"[+] Daily metrics merged and saved to daily_metrics.json ({len(sorted_days)} total days)")
        else:
            print(f"[-] Daily metrics API returned code {res_json.get('result')}: {res_json.get('message')}")
    except Exception as e:
        print(f"[-] Error fetching daily metrics: {e}")

    # 3. Pull overall EvoLab summary totals
    print("\nFetching overall EvoLab training status summary...")
    try:
        analyse_url = f"{web_base}/analyse/query"
        resp_summary = requests.get(analyse_url, headers=headers, timeout=15)
        resp_summary.raise_for_status()
        res_summary_json = resp_summary.json()

        if res_summary_json.get("result") == "0000" and "data" in res_summary_json:
            summary_data = res_summary_json["data"]
            with open("evolab_summary.json", "w") as f:
                json.dump(summary_data, f, indent=2)
            print("[+] EvoLab summary saved to evolab_summary.json")
        else:
            print(f"[-] EvoLab summary API returned code {res_summary_json.get('result')}: {res_summary_json.get('message')}")
    except Exception as e:
        print(f"[-] Error fetching EvoLab summary: {e}")

    # 4. Pull sleep metrics (only if specifically requested)
    if args.sleep:
        print("\n[!] WARNING: Fetching sleep data via mobile API. This will log you out of your phone COROS app.")
        print("Authenticating with mobile API...")
        try:
            m_token, m_user_id = mobile_login(email, password, mobile_base)
            print("[+] Mobile Login successful. Fetching sleep stages...")
            
            day_data_list = fetch_sleep(m_token, m_user_id, start_day, end_day, mobile_base)
            
            # Parse sleep records
            records = []
            for item in day_data_list:
                sd = item.get("sleepData", {})
                quality = item.get("performance")
                records.append({
                    "date": str(item.get("happenDay", "")),
                    "total_duration_minutes": sd.get("totalSleepTime"),
                    "phases": {
                        "deep_minutes": sd.get("deepTime"),
                        "light_minutes": sd.get("lightTime"),
                        "rem_minutes": sd.get("eyeTime"),
                        "awake_minutes": sd.get("wakeTime"),
                        "nap_minutes": sd.get("shortSleepTime"),
                    },
                    "avg_hr": sd.get("avgHeartRate"),
                    "min_hr": sd.get("minHeartRate"),
                    "max_hr": sd.get("maxHeartRate"),
                    "quality_score": quality if quality != -1 else None,
                })
            
            # Merge sleep records
            existing_sleep = {}
            if os.path.exists("sleep.json"):
                try:
                    with open("sleep.json", "r") as f:
                        data = json.load(f)
                        for rec in data:
                            existing_sleep[rec["date"]] = rec
                except Exception as e:
                    print(f"[*] Note: Could not parse existing sleep.json, overwriting ({e})")
                    
            for rec in records:
                existing_sleep[rec["date"]] = rec
                
            sorted_sleep = [existing_sleep[k] for k in sorted(existing_sleep.keys())]
            with open("sleep.json", "w") as f:
                json.dump(sorted_sleep, f, indent=2)
            print(f"[+] Sleep stages merged and saved to sleep.json ({len(sorted_sleep)} total days)")
        except Exception as e:
            print(f"[-] Error fetching sleep data: {e}")

if __name__ == "__main__":
    main()