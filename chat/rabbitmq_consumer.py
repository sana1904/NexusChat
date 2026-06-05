import os
import sys
import django
import pika
import json
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

# Setup Django so this standalone script can talk to our database
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chat_backend.settings')
django.setup()

from chat.models import ChatMessage

def callback(ch, method, properties, body):
    data = json.loads(body)
    msg_text = data['message']
    usr_text = data.get('username', 'Anonymous')
    rm_name = data.get('room_name', 'lobby') # Safely extract the room name

    # 1. Save it to the database with the specific room attached
    saved_msg = ChatMessage.objects.create(message=msg_text, username=usr_text, room_name=rm_name)
    print(f" [{rm_name}] {saved_msg.username}: '{saved_msg.message}'")

    # 2. Broadcast it ONLY to the unique room group!
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f'chat_{rm_name}', # DYNAMIC BROADCAST ROUTING!
        {
            'type': 'chat_message',
            'message': saved_msg.message,
            'username': saved_msg.username
        }
    )
    print(f" [x] Broadcasted to {rm_name}!")

def start_consuming():
    connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
    channel = connection.channel()
    channel.queue_declare(queue='chat_queue')

    channel.basic_consume(queue='chat_queue', on_message_callback=callback, auto_ack=True)
    print(' [*] Waiting for messages. To exit press CTRL+C')
    channel.start_consuming()

# THIS is the engine starter that went missing!
if __name__ == '__main__':
    start_consuming()
