"""A small Django app for local practice. No database is required."""
from django.http import JsonResponse
from django.urls import path

SECRET_KEY = "local-practice-only"
ROOT_URLCONF = "events"
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "testserver"]
EVENTS = [
    {"id": 1, "title": "Python Lab", "cancelled": False},
    {"id": 2, "title": "Code Picnic", "cancelled": True},
    {"id": 3, "title": "Git Night", "cancelled": False},
]


def schedule(request):
    items = [event["title"] for event in EVENTS if not event["cancelled"]]
    return JsonResponse({"events": items})


urlpatterns = [path("events/", schedule)]
