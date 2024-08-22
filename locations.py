import requests

def get_payout_partners(Country, page_size):
    params = {
        'Country': Country,
        'page_size': page_size,
    }
    response = requests.get("https://api-ubt.mukuru.com/taurus/v1/resources/pay-out-partners", params=params)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Error: {response.status_code}")
        return None

def payout_locations(guid_list):
    for guid in guid_list:
        response = requests.get(f"https://api-ubt.mukuru.com/taurus/v1/resources/pay-out-partners/{guid}/locations")
        if response.status_code == 200:
            print(response.json())
        else:
            print(f"Error fetching locations for GUID {guid}: {response.status_code}")

def filter_guid_by_country_code(data, Country):
    return [item['guid'] for item in data.get("items", []) if Country in item.get('countryCodes', [])]

if __name__ == "__main__":
    Country = input("Enter Country Code: ")
    page_size = 3
    data = get_payout_partners(Country, page_size)
    print("abcd\n", data, "\n")
    if data:
        guid_list = filter_guid_by_country_code(data, Country)
        payout_locations(guid_list)
    else:
        print("Failed to retrieve data.")
