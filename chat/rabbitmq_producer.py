import pika
import json

def send_message(message_text, username_text, room_name):
    connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
    channel = connection.channel()
    channel.queue_declare(queue='chat_queue')

    data = {
        'message': message_text,
        'username': username_text,
        'room_name': room_name # Package the room name!
    }

    channel.basic_publish(exchange='', routing_key='chat_queue', body=json.dumps(data))
    connection.close()
