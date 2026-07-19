import os
import json

def generate_smart_advice(route):
    walk = route["walk_to_transit_mins"]
    t_time = route["transit_time_mins"]
    r_time = route["rideshare_time_mins"]
    
    advice = []
    
    # Luggage / Walking Warning
    if walk > 12:
        advice.append(f"⚠️ **Heavy Luggage Warning:** Public transit requires a {walk}-minute walk upon arrival. If you have multiple bags or are traveling with children, a taxi or Uber is highly recommended for this specific route.")
    else:
        advice.append(f"🚶 **Easy Walk:** Once you exit the transit station, it's only a quick {walk}-minute walk to the heart of the neighborhood.")

    # Time Efficiency Check
    if t_time <= r_time:
        advice.append("🚆 **Beat the Traffic:** Taking public transit is actually faster than (or equal to) driving! We highly recommend the train/bus to bypass peak city gridlock.")
    elif (t_time - r_time) > 30:
        advice.append(f"🚗 **Time Saver:** Taking a rideshare saves you over 30 minutes compared to public transit. If you are in a rush, skip the train.")
        
    return "\n\n".join(advice)

def main():
    # Load the seed data we generated
    with open("data/seed_data.json", "r") as f:
        cities_data = json.load(f)

    # Load our Markdown layout blueprint
    with open("templates/route_template.md", "r") as f:
        template = f.read()

    # Create an output folder where Hugo expects content pages
    output_dir = "content/routes"
    os.makedirs(output_dir, exist_ok=True)

    page_count = 0

    for city in cities_data:
        airport = city["airport_code"]
        
        for route in city["routes"]:
            neighborhood = route["neighborhood_name"]
            
            # Generate the dynamic, smart advice using our logic rules
            smart_advice = generate_smart_advice(route)
            
            # Swap out the placeholders in our template with real data
            page_content = template.format(
                airport=airport,
                neighborhood=neighborhood,
                transit_cost=route["transit_cost"],
                transit_time=route["transit_time_mins"],
                walk_time=route["walk_to_transit_mins"],
                rideshare_cost=route["rideshare_cost"],
                rideshare_time=route["rideshare_time_mins"],
                smart_advice=smart_advice,
                local_tip=route["local_tip"]
            )
            
            # Create a clean URL-friendly filename (e.g., jfk-to-times-square.md)

	    # 1. Clean the neighborhood name to remove characters that break file systems
            clean_neighborhood = neighborhood.lower()
            clean_neighborhood = clean_neighborhood.replace(' ', '-')
            clean_neighborhood = clean_neighborhood.replace('/', '-')  # Fixes the slash bug
            clean_neighborhood = clean_neighborhood.replace('(', '')   # Removes open parenthesis
            clean_neighborhood = clean_neighborhood.replace(')', '')   # Removes close parenthesis
            
            # 2. Create a clean, URL-friendly filename
            filename = f"{airport.lower()}-to-{clean_neighborhood}.md"
            filepath = os.path.join(output_dir, filename)
            
            
            # Write the compiled page file
            with open(filepath, "w") as f:
                f.write(page_content)
                
            page_count += 1

    print(f"✅ Success! Generated {page_count} optimized programmatic SEO pages in '{output_dir}/'")

if __name__ == "__main__":
    main()