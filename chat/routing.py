from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    # This weird string just means "Capture whatever word comes after /chat/ and call it room_name"
    re_path(r'ws/chat/(?P<room_name>\w+)/$', consumers.ChatConsumer.as_asgi()),
]
