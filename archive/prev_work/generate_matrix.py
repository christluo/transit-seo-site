import json
import math
import os

# 1. Define standard starting hubs for tourists in NYC with real coordinates
TRAVELER_HUBS = [
    {"hub_name": "Times Square / West Side", "lat": 40.7580, "lon": -73.9855},
    {"hub_name": "Penn Station Area", "lat": 40.7505, "lon": -73.9934},
    {"hub_name": "Grand Central Terminal", "lat": 40.7527, "lon": -73.9772},
    {"hub_name": "JFK Airport", "lat": 40.6413, "lon": -73.7781}
]

def calculate_haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculates the absolute distance in miles between two coordinate points
    using the Haversine formula. Excellent for zero-cost routing frameworks.
    """
    if lat1 is None or lon1 is None or lat2 is None or lon2 is None:
        return float('inf')
        
    # Radius of the Earth in miles
    earth_radius = 3958.8
    
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    
    a = (math.sin(d_lat / 2) ** 2 + 
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2) ** 2)
    
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return earth_radius * c

def build_transit_matrix():
    print("📈 Initiating Spatial Travel Matrix Compiler...")
    
    # Load your successful Phase 1 dataset
    if not os.path.exists("restaurants_seed.json"):
        print("❌ Error: restaurants_seed.json not found in this folder. Run generate_seed.py first!")
        return

    with open("restaurants_seed.json", "r") as f:
        restaurants = json.load(f)

    matrix_itineraries = []

    # Loop through every possible pair permutation (Hub x Restaurant)
    for hub in TRAVELER_HUBS:
        print(f" -> Mapping connectivity routes for: {hub['hub_name']}")
        
        for res in restaurants:
            distance_mi = calculate_haversine_distance(
                hub["lat"], hub["lon"], 
                res.get("lat"), res.get("lon")
            )
            
            # Skip locations that couldn't be geo-mapped in Phase 1
            if distance_mi == float('inf'):
                continue
                
            # Programmatic Estimation Rules for NYC Navigation:
            # - If under 0.6 miles: It's walking distance (~10-12 mins)
            # - If over 0.6 miles: Recommend Subway (~15-45 mins depending on airport)
            if distance_mi <= 0.6:
                transit_mode = "Walking"
                est_time_mins = max(3, int(distance_mi * 20)) # 20 mins per mile walking rule
            else:
                transit_mode = "Subway / Transit"
                if "Airport" in hub["hub_name"]:
                    est_time_mins = int(distance_mi * 3.5) # Airport transit buffering
                else:
                    est_time_mins = int(10 + (distance_mi * 4.5)) # Standard NYC subway estimation rule

            # --- MULTI-SPOT BUNDLING ENGINE (Scenario 1 & 2) ---
            # Scan the dataset to check if another complementary spot (like Boba/Dessert)
            # is sitting right next to this restaurant for a 2-in-1 combo deal.
            bonus_combo = None
            for other_res in restaurants:
                if other_res["name"] != res["name"]:
                    proximity_dist = calculate_haversine_distance(
                        res.get("lat"), res.get("lon"),
                        other_res.get("lat"), other_res.get("lon")
                    )
                    # If an alternate spot is within a 3-minute walking bubble (0.15 miles)
                    if proximity_dist <= 0.15:
                        bonus_combo = {
                            "combo_partner": other_res["name"],
                            "partner_cuisine": other_res["cuisine_type"],
                            "partner_profile": other_res["style_profile"],
                            "walk_distance_mi": round(proximity_dist, 2)
                        }
                        break # Grab the first optimal neighborhood partner match

            # Compile the clean structural permutation dataset
            itinerary_node = {
                "origin_hub": hub["hub_name"],
                "target_restaurant": res["name"],
                "cuisine_type": res["cuisine_type"],
                "style_profile": res["style_profile"],
                "neighborhood": res["neighborhood_guess"],
                "distance_miles": round(distance_mi, 2),
                "recommended_mode": transit_mode,
                "estimated_travel_time_mins": est_time_mins,
                "proximity_bonus_combo": bonus_combo
            }
            
            matrix_itineraries.append(itinerary_node)

    # Save compiled relational database array to a final manifest file
    output_filename = "compiled_transit_matrix.json"
    with open(output_filename, "w") as f:
        json.dump(matrix_itineraries, f, indent=2)
        
    print(f"\n✅ Phase 2 Complete! {len(matrix_itineraries)} unique transit routes calculated.")
    print(f"💾 Structural manifest array saved to: {output_filename}")

if __name__ == "__main__":
    build_transit_matrix()