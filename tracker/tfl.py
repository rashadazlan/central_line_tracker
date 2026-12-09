# pip install requests
import requests
from django.conf import settings

BASE_URL = "https://api.tfl.gov.uk"

def get_status(line_id="central"):
    params = {}
    if getattr(settings, "TFL_APP_KEY", None):
        params["app_key"] = settings.TFL_APP_KEY
    
    response = requests.get(
        f"{BASE_URL}/Line/{line_id}/Status",
        params=params,
        timeout=10,
    )

    response.raise_for_status()

    line = response.json()[0]
    status = line["lineStatuses"][0]

    return {
        "name": line["name"],
        "status": status["statusSeverityDescription"],
        "reason": status.get("reason"),
    }