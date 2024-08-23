from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
import requests

# Mock user database for demonstration
mock_users = {
    "user1": "password1",
    "user2": "password2",
}

def get_payout_partners(Country, page_size):
    """Fetch payout partners for a given country code and page size."""
    params = {'Country': Country, 'page_size': page_size}
    try:
        response = requests.get("https://api-ubt.mukuru.com/taurus/v1/resources/pay-out-partners", params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")
        return None

def payout_locations(guid_list):
    """Fetch locations for a list of payout partner GUIDs."""
    locations = []
    for guid in guid_list:
        try:
            response = requests.get(f"https://api-ubt.mukuru.com/taurus/v1/resources/pay-out-partners/{guid}/locations")
            response.raise_for_status()
            locations.extend(response.json().get('items', []))
        except requests.exceptions.RequestException as e:
            print(f"Error fetching locations for GUID {guid}: {e}")
    return locations

def filter_guid_by_country_code(data, Country):
    """Filter and return GUIDs of payout partners that match the country code."""
    return [item['guid'] for item in data.get("items", []) if Country in item.get('countryCodes', [])]

def create_login_page():
    """Create and return the login page layout."""
    layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

    # Username input
    username_input = TextInput(hint_text='Username', size_hint_y=None, height=40)
    layout.add_widget(username_input)

    # Password input
    password_input = TextInput(hint_text='Password', size_hint_y=None, height=40, password=True)
    layout.add_widget(password_input)

    # Login button
    login_button = Button(text='Login', size_hint_y=None, height=40)
    login_button.bind(on_press=lambda instance: login(username_input.text, password_input.text))
    layout.add_widget(login_button)

    # Sign up button
    sign_up_button = Button(text='Sign Up', size_hint_y=None, height=40)
    sign_up_button.bind(on_press=lambda instance: sign_up(username_input.text, password_input.text))
    layout.add_widget(sign_up_button)

    return layout

def create_home_page():
    """Create and return the home page layout."""
    layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

    welcome_label = Label(text='Welcome to the Mukuru Payout Partners Locator', size_hint_y=None, height=50)
    layout.add_widget(welcome_label)

    search_button = Button(text='Go to Search', size_hint_y=None, height=50)
    search_button.bind(on_press=lambda instance: switch_to_search_page())
    layout.add_widget(search_button)

    return layout

def create_search_page():
    """Create and return the search page layout."""
    layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

    # Country code input
    country_code_input = TextInput(hint_text='Enter country code', size_hint_y=None, height=40)
    layout.add_widget(country_code_input)

    # Search button
    search_button = Button(text='Search Payout Partners', size_hint_y=None, height=40)
    search_button.bind(on_press=lambda instance: search_payout_partners(country_code_input, partner_spinner))
    layout.add_widget(search_button)

    # Spinner for payout partners
    partner_spinner = Spinner(size_hint_y=None, height=40)
    partner_spinner.partner_guids = []  # Store GUIDs
    partner_spinner.bind(text=lambda spinner, text: on_partner_select(spinner, text, location_input, results_label))
    layout.add_widget(partner_spinner)

    # Location details input
    location_input = TextInput(hint_text='Enter location details to search', size_hint_y=None, height=40)
    layout.add_widget(location_input)

    # Results scrollable area
    results_scrollview = ScrollView(size_hint=(1, 1), size=(600, 400))
    results_box = BoxLayout(orientation='vertical', spacing=10, padding=10)
    results_label = Label(text='Results will appear here', size_hint_y=None, height=400)
    results_box.add_widget(results_label)
    results_scrollview.add_widget(results_box)
    layout.add_widget(results_scrollview)

    return layout

def login(username, password):
    """Handle login functionality."""
    if username in mock_users and mock_users[username] == password:
        print("Login successful")
        switch_to_home_page()
    else:
        print("Invalid credentials")
        # Show an error message or prompt the user to try again
        error_label = Label(text='Invalid username or password', size_hint_y=None, height=40)
        App.get_running_app().root.add_widget(error_label)

def sign_up(username, password):
    """Handle sign-up functionality."""
    if username not in mock_users:
        mock_users[username] = password
        print("Sign up successful")
        switch_to_home_page()
    else:
        print("Username already exists")
        # Show an error message or prompt the user to choose a different username
        error_label = Label(text='Username already exists', size_hint_y=None, height=40)
        App.get_running_app().root.add_widget(error_label)

def switch_to_login_page():
    """Switch to the login page."""
    app = App.get_running_app()
    app.root.clear_widgets()
    app.root.add_widget(create_login_page())

def switch_to_home_page():
    """Switch to the home page."""
    app = App.get_running_app()
    app.root.clear_widgets()
    app.root.add_widget(create_home_page())

def switch_to_search_page():
    """Switch to the search page."""
    app = App.get_running_app()
    app.root.clear_widgets()
    app.root.add_widget(create_search_page())

def search_payout_partners(country_code_input, partner_spinner):
    """Fetch and display payout partners based on country code input."""
    country_code = country_code_input.text.strip()
    if not country_code:
        partner_spinner.values = []
        partner_spinner.partner_guids = []
        return

    data = get_payout_partners(country_code, page_size=3)
    if data:
        guid_list = filter_guid_by_country_code(data, country_code)
        partner_names = [item['name'] for item in data.get("items", []) if item['guid'] in guid_list]

        if partner_names:
            partner_spinner.values = partner_names
            partner_spinner.partner_guids = guid_list
        else:
            partner_spinner.values = ['No partners found']
            partner_spinner.partner_guids = []
    else:
        partner_spinner.values = ['Error fetching data']
        partner_spinner.partner_guids = []

def on_partner_select(spinner, text, location_input, results_label):
    """Fetch and display locations for the selected payout partner."""
    if text == 'No partners found' or text == 'Error fetching data':
        results_label.text = text
        return

    selected_partner_index = spinner.values.index(text)
    partner_guid = spinner.partner_guids[selected_partner_index]

    locations = payout_locations([partner_guid])
    location_query = location_input.text.strip().lower()
    matching_locations = [
        f"Name: {location.get('name', 'N/A')}\nAddress: {location.get('address', 'N/A')}\nContact: {location.get('contact', 'N/A')}\n"
        for location in locations if location_query in location.get('name', '').lower()
    ]

    results_label.text = '\n\n'.join(matching_locations) if matching_locations else 'No matching locations found.'

class MyApp(App):
    def build(self):
        return create_login_page()

if __name__ == '__main__':
    MyApp().run()
