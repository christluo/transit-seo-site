import os
import time
import json
from google import genai
from google.genai import types
from pydantic import BaseModel

# 1. Initialize the modern Gemini client
# Assumes you ran: export GEMINI_API_KEY="your-key-here" in your Mac terminal
client = genai.Client()

# 2. Define the exact JSON structure we want back
class RouteDetails(BaseModel):
    neighborhood_name: str
    transit_cost: str
    transit_time_mins: int
    walk_to_transit_mins: int
    rideshare_cost: str
    rideshare_time_mins: int
    local_tip: str

class CityTransitData(BaseModel):
    airport_code: str
    city_name: str
    routes: list[RouteDetails]

def fetch_city_data(airport_code):
    print(f"Fetching transit data for {airport_code}...")
    
    prompt = f"""
    You are a local transit expert. For the city served by the airport code '{airport_code}', 
    identify the 10 most popular tourist neighborhoods or landmarks. For each location, 
    provide accurate, realistic data comparing public transit vs rideshare/taxi options from the airport.
    """
    
    # Requesting structured JSON matching our template
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=CityTransitData,
            temperature=0.2 # Low temperature for more factual, consistent numbers
        ),
    )
    
    return json.loads(response.text)

def main():
    # Load your seed airports
    airports_file = "data/airports.txt"
    if not os.path.exists(airports_file):
        print(f"Please create {airports_file} with one airport code per line.")
        return

    with open(airports_file, "r") as f:
        airports = [line.strip().upper() for line in f if line.strip()]

    all_scraped_data = []

    for idx, airport in enumerate(airports):
        try:
            city_data = fetch_city_data(airport)
            all_scraped_data.append(city_data)
            
            # Save progress incrementally so we don't lose data if interrupted
            with open("data/seed_data.json", "w") as f:
                json.dump(all_scraped_data, f, indent=2)
                
            # Throttling: Safe buffer to stay well below the 15 Requests Per Minute limit
            if idx < len(airports) - 1:
                print("Sleeping 5 seconds to safeguard API quota...")
                time.sleep(5)
                
        except Exception as e:
            print(f"❌ Error fetching data for {airport}: {e}")
            continue

    print("✅ Automated data pipeline run complete! Output saved to data/seed_data.json")

if __name__ == "__main__":
    main()