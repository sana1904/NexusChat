from django.contrib import admin
from django.urls import path
from chat.views import chat_room

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', chat_room, name='default_lobby'), # Defaults to 'lobby'
    path('<str:room_name>/', chat_room, name='dynamic_room'), # Creates a room from the URL!
]
