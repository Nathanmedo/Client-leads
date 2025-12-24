import os
import time
import requests
from dotenv import load_dotenv
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime


load_dotenv()

# ---------------- CONFIG ---------------- #
API_KEY = os.getenv("GOOGLE_PLACES_API_KEY")
print(API_KEY)
if not API_KEY:
    raise ValueError("Set GOOGLE_PLACES_API_KEY in your environment")

SERVICE_ACCOUNT_FILE = "./client-info-script-dec5f3a6ee6f.json"  # path to your JSON key
INPUT_SHEET_NAME = "business_queries"  # sheet containing locations + business types
OUTPUT_SHEET_NAME = "no-website-business-leads"  # where results are saved

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]
creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
gc = gspread.authorize(creds)

input_sheet = gc.open(INPUT_SHEET_NAME).sheet1
output_sheet = gc.open(OUTPUT_SHEET_NAME).sheet1

BASE_SEARCH_URL = "https://maps.googleapis.com/maps/api/place/textsearch/json"
BASE_DETAILS_URL = "https://maps.googleapis.com/maps/api/place/details/json"

# ---------------- FUNCTIONS ---------------- #
def search_places(query, api_key):
    all_places = []
    params = {"query": query, "key": api_key}
    
    while True:
        resp = requests.get(BASE_SEARCH_URL, params=params).json()
        if "error_message" in resp:
            print(f"API Error: {resp.get('error_message')}")
        if resp.get("status") != "OK" and resp.get("status") != "ZERO_RESULTS":
             print(f"API Status: {resp.get('status')}")
             
        results = resp.get("results", [])
        if not results:
             print(f"Full API Response: {resp}")
        all_places.extend(results)
        
        next_page_token = resp.get("next_page_token")
        if not next_page_token:
            break
        time.sleep(2)
        params = {"pagetoken": next_page_token, "key": api_key}
    
    return all_places

def get_place_details(place_id, api_key):
    params = {
        "place_id": place_id,
        "fields": "name,formatted_address,website,formatted_phone_number",
        "key": api_key
    }
    resp = requests.get(BASE_DETAILS_URL, params=params).json()
    return resp.get("result", {})

def run_scrape():
    # Read input queries from input sheet
    queries = input_sheet.get_all_records()  # expect columns: Location, BusinessType
    
    for q in queries:
        location = q.get("Location")
        business_type = q.get("BusinessType")
        if not location or not business_type:
            continue
        query_str = f"{business_type} in {location}"
        print(f"[{datetime.now()}] Searching: {query_str}")
        
        places = search_places(query_str, API_KEY)
        print(f"[{datetime.now()}] Found {len(places)} places. Fetching details...")

        places = [p for p in places if p.get("rating", 0) >= 3.9]

        print(f"[{datetime.now()}] {len(places)} places meet rating threshold. Fetching details...")
        
        for place in places:
            place_id = place.get("place_id")
            details = get_place_details(place_id, API_KEY)
            
            if "website" not in details:
                row = [
                    details.get("name", ""),
                    details.get("formatted_address", ""),
                    details.get("formatted_phone_number", ""),
                    business_type,
                    location,
                    details.get("website", ""),
                    str(datetime.now())
                ]
                output_sheet.append_row(row)
                print(f"Added: {details.get('name')}")

def main():
    while True:
        try:
            run_scrape()
            print(f"[{datetime.now()}] Sleeping 1 hours...")
            time.sleep(3600) # 1hour
        except Exception as e:
            print(f"Error: {e}. Retrying in 1 minute...")
            time.sleep(60)

if __name__ == "__main__":
    main()
