from django.shortcuts import render
from .models import ChatMessage

def chat_room(request, room_name='lobby'):
    # Fetch only the messages that belong to this specific room
    messages = ChatMessage.objects.filter(room_name=room_name).order_by('-timestamp')

    # Pass the room_name down to the HTML template
    return render(request, 'chat/index.html', {
        'messages': messages,
        'room_name': room_name
    })
