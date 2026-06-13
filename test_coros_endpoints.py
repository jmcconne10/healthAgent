import os
import requests
import hashlib
import json
from dotenv import load_dotenv

# Load credentials from .env
load_dotenv()
email = os.environ.get("COROS_EMAIL")
password = os.environ.get("COROS_PASSWORD")

if not email or not password:
    print("[-] Error: Missing COROS_EMAIL or COROS_PASSWORD in .env file.")
    exit(1)

region = os.environ.get("COROS_REGION", "us").lower()
if region == "eu":
    web_base = "https://teameuapi.coros.com"
else:
    web_base = "https://teamapi.coros.com"

results = {
    "region": region,
    "web_base": web_base,
    "log": [],
    "responses": {}
}

def log_msg(msg):
    print(msg)
    results["log"].append(msg)

def login():
    login_url = f"{web_base}/account/login"
    request_data = {
        "account": email,
        "accountType": 2,
        "pwd": hashlib.md5(password.encode()).hexdigest(),
    }
    try:
        resp = requests.post(login_url, json=request_data, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if data.get("result") == "0000" or data.get("code") == 0:
            return data["data"]["accessToken"], data["data"]["userId"]
        else:
            log_msg(f"[-] Login failed: {data}")
            return None, None
    except Exception as e:
        log_msg(f"[-] Exception during login: {e}")
        return None, None

log_msg("[*] Starting diagnostic headers test suite...")
web_token, web_user_id = login()

if not web_token:
    log_msg("[-] Aborting tests due to login failure.")
    exit(1)

log_msg(f"[+] Login successful. User ID: {web_user_id}")

# Construct the exact headers required by the COROS Web API
web_headers = {
    "accessToken": web_token,
    "accesstoken": web_token,
    "yfheader": json.dumps({"userId": str(web_user_id)}),
    "Accept": "application/json, text/plain, */*"
}

# 1. Test GET /analyse/query (EvoLab totals)
analyse_url = f"{web_base}/analyse/query"
try:
    log_msg(f"\n[*] Requesting GET {analyse_url}...")
    r = requests.get(analyse_url, headers=web_headers, timeout=10)
    log_msg(f"    Status: {r.status_code}")
    if r.status_code == 200:
        json_data = r.json()
        results["responses"]["analyse_query"] = json_data
        result_code = json_data.get("result")
        msg = json_data.get("message", "")
        log_msg(f"    Result Code: {result_code} | Msg: {msg}")
        
        if result_code == "0000" and "data" in json_data:
            log_msg("[+] Success! EvoLab metrics retrieved.")
            data = json_data["data"]
            if isinstance(data, dict):
                log_msg(f"    Data keys: {list(data.keys())}")
        else:
            log_msg(f"    [-] Failed: {json_data}")
except Exception as e:
    log_msg(f"    [-] Exception: {e}")

# 2. Test GET /analyse/dayDetail/query (Daily metrics)
day_detail_url = f"{web_base}/analyse/dayDetail/query"
try:
    params = {
        "startDay": "20260501",
        "endDay": "20260612"
    }
    log_msg(f"\n[*] Requesting GET {day_detail_url} with params {params}...")
    r = requests.get(day_detail_url, params=params, headers=web_headers, timeout=10)
    log_msg(f"    Status: {r.status_code}")
    if r.status_code == 200:
        json_data = r.json()
        results["responses"]["dayDetail_query"] = json_data
        result_code = json_data.get("result")
        msg = json_data.get("message", "")
        log_msg(f"    Result Code: {result_code} | Msg: {msg}")
        
        if result_code == "0000" and "data" in json_data:
            data = json_data["data"]
            day_list = data.get("dayList", [])
            week_list = data.get("weekList", [])
            log_msg(f"[+] Success! Retrieved {len(day_list)} days of daily metrics.")
            log_msg(f"    Retrieved {len(week_list)} weekly load recommendation entries.")
            if day_list:
                log_msg(f"    First day keys: {list(day_list[0].keys())}")
                log_msg(f"    First day sample (HRV/RHR/Load): happenDay={day_list[0].get('happenDay')}, RHR={day_list[0].get('rhr')}, HRV={day_list[0].get('avgSleepHrv')}, Load={day_list[0].get('trainingLoad')}")
        else:
            log_msg(f"    [-] Failed: {json_data}")
except Exception as e:
    log_msg(f"    [-] Exception: {e}")

output_file = "diagnostic_results.json"
with open(output_file, "w") as f:
    json.dump(results, f, indent=2)

log_msg(f"\n[+] Diagnostic results written to {output_file}")
