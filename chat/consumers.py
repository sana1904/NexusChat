import json
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async
from .rabbitmq_producer import send_message

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # 1. Grab the room name directly from the URL route
        self.room_name = self.scope['url_route']['kwargs']['room_name']

        # 2. Create a unique group name (e.g., 'chat_gaming')
        self.room_group_name = f'chat_{self.room_name}'

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)

        if data.get('is_typing') is not None:
            # Broadcast typing only to people in THIS room
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'typing_indicator',
                    'username': data['username'],
                    'is_typing': data['is_typing']
                }
            )
        else:
            # Pass the message, username, AND room_name into the RabbitMQ Queue!
            msg = data['message']
            usr = data['username']
            rm = self.room_name
            await sync_to_async(send_message)(msg, usr, rm)

    async def typing_indicator(self, event):
        await self.send(text_data=json.dumps({
            'username': event['username'],
            'is_typing': event['is_typing']
        }))

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'username': event['username']
        }))
