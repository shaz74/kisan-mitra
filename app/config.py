# Configuration for Kisan Mitra.
#
# The OpenWeatherMap key used to live here as a hardcoded string. It is read
# from the environment now so that no live credential sits in the repository.
# Nothing in the app calls it at the moment; if you add a weather lookup,
# export OPENWEATHER_API_KEY before starting the server.
import os

weather_api_key = os.getenv("OPENWEATHER_API_KEY", "")
