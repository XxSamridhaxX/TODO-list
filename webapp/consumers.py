from channels.generic.websocket import AsyncWebsocketConsumer
import json 

class TaskConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()
        await self.send(text_data = json.dumps({'message':'Connected to WebSocket!'}))

    async def disconnect(self, close_code):
        pass

    async def receive(self, text_data):
        data = json.loads(text_data)
        task_title = data.get('title',"")
        await self.send(text_data = json.dumps({
            'message': f"Task received: {task_title}"
        }))