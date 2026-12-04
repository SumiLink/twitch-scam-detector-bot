import requests
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_NAME = os.getenv("TWITCH_CHANNEL")

headers = {
    "Authorization": f"Bearer {BOT_TOKEN}",
    "Client-Id": os.getenv("TWITCH_CLIENT_ID")
}

response = requests.get(
    f"https://api.twitch.tv/helix/users?login={CHANNEL_NAME}",
    headers=headers
)

print("Status Code:", response.status_code)
print("Response JSON:", response.json())

if response.status_code == 200:
    data = response.json()
    if "data" in data and len(data["data"]) > 0:
        print("Bot ID:", data["data"][0]["id"])
    else:
        print("No user data found.")
