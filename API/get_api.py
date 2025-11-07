import requests
import os
from dotenv import load_dotenv

load_dotenv()

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = os.getenv("RAPIDAPI_HOST")

url = "https://crickbuzz-official-apis.p.rapidapi.com/matches/live"

headers = {
	"x-rapidapi-key": RAPIDAPI_KEY,
	"x-rapidapi-host": RAPIDAPI_HOST
}

response = requests.get(url, headers=headers)

print(response.json())