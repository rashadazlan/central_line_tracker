import requests
from django.conf import settings

BASE_URL = "https://api.tfl.gov.uk"

def _get_params():
    params = {}
    if getattr(settings, "TFL_APP_KEY", None):
        params["app_key"] = settings.TFL_APP_KEY
    return params

def get_status(line_id="central"):
    response = requests.get(f"{BASE_URL}/Line/{line_id}/Status", params=_get_params(), timeout=10)
    response.raise_for_status()
    line = response.json()[0]
    status = line["lineStatuses"][0]
    return {
        "name": line["name"],
        "status": status["statusSeverityDescription"],
        "reason": status.get("reason"),
    }

def get_stations(line_id="central"):
    response = requests.get(f"{BASE_URL}/Line/{line_id}/StopPoints", params=_get_params(), timeout=10)
    response.raise_for_status()
    stations = []
    for stop in response.json():
        stations.append({
            "id": stop["naptanId"],
            "name": stop["commonName"].replace(" Underground Station", ""),
            "lat": stop["lat"],
            "lon": stop["lon"],
        })
    return stations

def get_station_arrivals(station_id, line_id="central"):
    response = requests.get(f"{BASE_URL}/Line/{line_id}/Arrivals/{station_id}", params=_get_params(), timeout=10)
    response.raise_for_status()
    
    # Sort arrivals by soonest first and take the top 4
    arrivals = sorted(response.json(), key=lambda x: x["timeToStation"])[:4]
    return [
        {
            "destination": item.get("destinationName", "Unknown").replace(" Underground Station", ""),
            "platform": item.get("platformName", ""),
            "minutes": round(item["timeToStation"] / 60),
        }
        for item in arrivals
    ]