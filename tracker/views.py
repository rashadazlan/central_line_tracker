from django.shortcuts import render

# Create your views here.

from django.shortcuts import render
import requests
from tracker.tfl import get_status  # Adjust import to match where you saved get_status

def central_line_view(request):
    context = {}
    try:
        context["line"] = get_status("central")
    except requests.RequestException:
        context["error"] = "Could not retrieve Central line status at this time."
        
    return render(request, "line_status.html", context)
