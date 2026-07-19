import os
import json
import time
from google import genai
from google.genai import types

# Initialize our Gemini Client
client = genai.Client()

def clean_filename(text):
    return text.lower().replace(" ", "-").replace("/", "").replace("---", "-").strip("-")

def execute_page_generation_loop():
    # --- STABLE FALLBACK CONFIGURATION ---
    TARGET_MODEL = "gemini-2.5-flash"  # 🔄 Downgraded from 2.5 to bypass global server overload blocks
    MAX_BATCH_SIZE = 30                # 📈 Expanding batch scope safely for the 1.5 pool
    PACING_DELAY = 12                  # ⏳ Pacing rest gap in seconds
    # ------------------------------------

    print(f"🏗️  Launching Fallback Content Engine (Target Model: {TARGET_MODEL})...")
    
    matrix_file = "compiled_transit_matrix.json"
    if not os.path.exists(matrix_file):
        print(f"❌ Error: {matrix_file} not found. Run generate_matrix.py first!")
        return

    with open(matrix_file, "r") as f:
        itineraries = json.load(f)

    generated_this_run = 0

    for item in itineraries:
        if generated_this_run >= MAX_BATCH_SIZE:
            print(f"\n✋ Batch Completed: Generated {MAX_BATCH_SIZE} content pages this flight. Pausing engine.")
            break

        origin = item["origin_hub"]
        restaurant = item["target_restaurant"]
        cuisine = item["cuisine_type"]
        profile = item["style_profile"]
        neighborhood = item["neighborhood"]
        distance = item["distance_miles"]
        mode = item["recommended_mode"]
        time_est = item["estimated_travel_time_mins"]
        combo = item["proximity_bonus_combo"]

        # Track file state
        seo_slug = clean_filename(f"{origin}-to-{restaurant}")
        file_path = os.path.join("output_pages", f"{seo_slug}.md")
        
        # Instantly bypass assets already stored on your hard drive
        if os.path.exists(file_path):
            continue

        print(f"🚀 Processing Asset [{generated_this_run + 1}/{MAX_BATCH_SIZE}]: {origin} -> {restaurant}")

        prompt = (
            f"You are a local NYC transit and culinary expert writing a hyper-local travel guide.\n"
            f"Write a comprehensive, scannable guide for a tourist trying to travel from {origin} to the "
            f"legendary food spot '{restaurant}' located in {neighborhood}.\n\n"
            f"CRITICAL DATA METRICS TO INTEGRATE:\n"
            f"- Distance: {distance} miles\n"
            f"- Recommended Transit Mode: {mode}\n"
            f"- Estimated Navigation Time: {time_est} minutes\n"
            f"- Culinary Style: This spot serves authentic {cuisine} and fits a '{profile}' dining vibe.\n"
        )

        if combo:
            prompt += (
                f"- PROXIMITY BONUS COMBO: Inform the user that the viral spot '{combo['combo_partner']}' "
                f"({combo['partner_profile']}) is located just {combo['walk_distance_mi']} miles away "
                f"and explain how to hit both back-to-back seamlessly.\n"
            )

        prompt += (
            "\nFormat your entire response using clean, publication-ready Markdown layout formatting. "
            "Start immediately with a standard Frontmatter metadata block containing 'title' and 'description' tags, "
            "then follow up with direct, high-utility headings: '## The Transit Blueprint', '## The Culinary Vibe', "
            "and '## What to Order'. Avoid generic conversational filler intro sentences."
        )

        try:
            # Call the highly available 1.5 model pool
            response = client.models.generate_content(
                model=TARGET_MODEL,
                contents=prompt
            )
            
            os.makedirs("output_pages", exist_ok=True)
            with open(file_path, "w") as out_file:
                out_file.write(response.text)
                
            generated_this_run += 1
            
            print(f"⏳ Rest-pacing loop for {PACING_DELAY}s...")
            time.sleep(PACING_DELAY)

        except Exception as e:
            print(f"❌ Connection rejected. Server error metrics: {e}")
            return

    print(f"\n✅ Session complete. Total valid files now resting in output_pages: {len(os.listdir('output_pages'))}")

if __name__ == "__main__":
    if not os.environ.get("GEMINI_API_KEY"):
        print("❌ Error: GEMINI_API_KEY environment variable missing.")
        exit(1)
    execute_page_generation_loop()