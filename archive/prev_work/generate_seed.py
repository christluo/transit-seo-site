import os
import json
import time
import requests
from google import genai
from google.genai import types

# 1. Initialize our free Google Gemini Client
client = genai.Client()

def generate_viral_spots_with_gemini():
    """
    Bypasses external cloud scrapers by leveraging Gemini to programmatically
    generate a curated list of top NYC viral and legendary food locations.
    """
    print("🤖 Prompting Gemini to generate the live NYC restaurant dataset...")
    
    prompt = (
        "Act as a local New York City food expert and social trend analyst. "
        "Generate a dense dataset of 25 legendary, highly ranked, or TikTok/Instagram viral "
        "food spots across Manhattan and Brooklyn that a tourist should not miss. "
        "Include a diverse mix of cuisines: Cantonese/Dim Sum, Sichuan, Pizza, Boba, Ice Cream, and Deli. "
        "For each spot, return a valid JSON object containing exactly these keys:\n"
        "- 'name': Official restaurant name\n"
        "- 'cuisine_type': The specific food style (e.g., 'Cantonese BBQ', 'Sichuan', 'Pizza', 'Boba')\n"
        "- 'style_profile': Must be one of these: 'Real Meal', 'Fast-Casual', 'Sit-down Destination', 'Snack/Dessert'\n"
        "- 'neighborhood_guess': The NYC neighborhood it is in (e.g., 'Chinatown', 'Williamsburg')\n\n"
        "Return the final dataset strictly as a clean JSON list of objects, with no markdown code block wrapping."
    )

    # Use the ultra-fast gemini-2.5-flash model
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
        ),
    )
    
    try:
        data = json.loads(response.text)
        print(f"📥 Gemini successfully generated {len(data)} high-intent restaurant nodes.")
        return data
    except json.JSONDecodeError:
        print("❌ Error parsing Gemini output into JSON. Raw response text:")
        print(response.text)
        return []

def append_geocoding_data(restaurant_list):
    """
    Converts text entities into physical geographic map metrics via OpenStreetMap.
    """
    print("🌍 Resolving spatial coordinate nodes via OpenStreetMap...")
    enriched_list = []
    
    for item in restaurant_list:
        name = item.get("name")
        print(f" -> Geo-mapping: {name}")
        
        # OpenStreetMap Nominatim Geocoding API
        url = f"https://nominatim.openstreetmap.org/search?q={name},+New+York+City&format=json"
        headers = {'User-Agent': 'TransitBitesSEOEngine/1.0'}
        
        try:
            res = requests.get(url, headers=headers).json()
            if res:
                item["lat"] = float(res[0]["lat"])
                item["lon"] = float(res[0]["lon"])
                item["formatted_address"] = res[0]["display_name"]
            else:
                item["lat"] = None
                item["lon"] = None
                item["formatted_address"] = f"Unresolved Location, {item.get('neighborhood_guess', 'NYC')}"
        except Exception as e:
            item["lat"] = None
            item["lon"] = None
            
        enriched_list.append(item)
        # 1-second delay to comply with OpenStreetMap's free usage policy
        time.sleep(1)
        
    return enriched_list

if __name__ == "__main__":
    # Safety gate check for API key
    if not os.environ.get("GEMINI_API_KEY"):
        print("❌ Error: GEMINI_API_KEY environment variable not found.")
        print("Please run: export GEMINI_API_KEY='your_key_here' in terminal first.")
        exit(1)
        
    # Execute Self-Contained Pipeline
    restaurant_nodes = generate_viral_spots_with_gemini()
    
    if restaurant_nodes:
        final_seed_data = append_geocoding_data(restaurant_nodes)
        
        # Save output dataset to a local JSON file
        output_filename = "restaurants_seed.json"
        with open(output_filename, "w") as f:
            json.dump(final_seed_data, f, indent=2)
            
        print(f"\n✅ Data Machine Complete! Seed database saved to: {output_filename}")
    else:
        print("❌ Pipeline aborted due to empty dataset generation.")