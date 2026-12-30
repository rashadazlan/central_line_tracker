# Create your views here.

from django.shortcuts import render
import requests
import json
from django.http import JsonResponse
from tracker.tfl import get_status, get_stations, get_station_arrivals  # Adjust import to match where you saved get_status

def central_line_view(request):
    context = {}
    try:
        context["line"] = get_status("central")
        context["stations"] = get_stations("central")
    except requests.RequestException:
        context["error"] = "Could not retrieve Central line status at this time."
        context["stations"] = []
        
    return render(request, "line_status.html", context)

def station_info_api(request, station_id):
    try:
        arrivals = get_station_arrivals(station_id, "central")
        return JsonResponse({"arrivals": arrivals})
    except requests.RequestException:
        return JsonResponse({"error": "Could not load live arrivals."}, status=502)