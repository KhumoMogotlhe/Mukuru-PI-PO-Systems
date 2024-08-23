from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

def get_all_payout_partners(Country):
    """Fetch all payout partners for a given country code."""
    all_data = []
    page_size = 100
    page = 1
    while True:
        params = {
            'Country': Country,
            'page_size': page_size,
            'page': page,
        }
        response = requests.get("https://api-ubt.mukuru.com/taurus/v1/resources/pay-out-partners", params=params)
        print(f"Fetching page {page} with params: {params}")  # Debugging line
        if response.status_code == 200:
            data = response.json()
            print(f"Response data: {data}")  # Debugging line
            items = data.get("items", [])
            all_data.extend(items)
            if len(items) < page_size or page >= data.get("totalPages", 1):
                break  # Stop if there are no more items to fetch or last page is reached
            page += 1  # Go to the next page
        else:
            print(f"Error: {response.status_code} - {response.text}")  # Detailed error logging
            break
    return all_data

def payout_locations(guid_list):
    """Fetch locations for a list of payout partner GUIDs."""
    locations = []
    for guid in guid_list:
        response = requests.get(f"https://api-ubt.mukuru.com/taurus/v1/resources/pay-out-partners/{guid}/locations")
        print(f"Fetching locations for GUID: {guid}")  # Debugging line
        if response.status_code == 200:
            data = response.json()
            print(f"Locations data: {data}")  # Debugging line
            for item in data.get('items', []):
                location = {
                    'latitude': item['coordinates']['latitude'],
                    'longitude': item['coordinates']['longitude'],
                    'image': item.get('image', '')  
                }
                locations.append(location)
        else:
            print(f"Error fetching locations for GUID {guid}: {response.status_code} - {response.text}")  # Detailed error logging
    return locations

def filter_guid_by_country_code(data, Country):
    """Filter and return GUIDs of payout partners that match the country code."""
    return [item['guid'] for item in data if Country in item.get('countryCodes', [])]

@app.route('/')
def welcome():
    return render_template('welcome.html')

@app.route('/search')
def search():
    return render_template('search.html')

@app.route('/get_locations', methods=['POST'])
def get_locations():
    country = request.form['country']
    print(f"Country code received: {country}")  # Debugging line
    data = get_all_payout_partners(country)
    if data:
        guid_list = filter_guid_by_country_code(data, country)
        locations = payout_locations(guid_list)
        return jsonify(locations)
    else:
        return jsonify({"error": "Failed to retrieve data."}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5004)
 