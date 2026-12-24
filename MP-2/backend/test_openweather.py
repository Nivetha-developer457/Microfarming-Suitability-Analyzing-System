import requests

# -----------------------------
# YOUR WEATHER API KEY
# -----------------------------
API_KEY = "1c3b16ed295e4271be9ad89fcbbb39961"  # <-- Your new OpenWeatherMap API key

# -----------------------------
# GET LOCATION (AUTO + MANUAL)
# -----------------------------
def get_auto_location():
    """Automatically detect user location using IP"""
    try:
        ip_data = requests.get("https://ipinfo.io").json()
        return ip_data["city"]
    except:
        return None

print("\n--- Plant Growth Weather System ---")

# Try auto-detect location
auto_city = get_auto_location()

if auto_city:
    print(f"Auto-detected location: {auto_city}")
else:
    print("Auto-location failed.")

# Ask user for city (press ENTER to use auto)
city = input("Enter your city (Press Enter to use auto-location): ")

if city.strip() == "":
    if auto_city:
        city = auto_city
    else:
        city = "Erode"   # default backup

print(f"\nFetching weather for: {city}...\n")

# -----------------------------
# CALL WEATHER API (OpenWeatherMap)
# -----------------------------
url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

response = requests.get(url)
data = response.json()

# -----------------------------
# DISPLAY WEATHER
# -----------------------------

if data.get("cod") != 200:
    print("❌ Error:", data.get("message", "Unknown error"))
else:
    print("Location:", data["name"])
    print("Country:", data["sys"]["country"])
    print("Temperature:", data["main"]["temp"], "°C")
    print("Humidity:", data["main"]["humidity"], "%")
    print("Wind:", data["wind"]["speed"], "m/s")
    print("Condition:", data["weather"][0]["main"])
    print("Feels Like:", data["main"]["feels_like"], "°C")
