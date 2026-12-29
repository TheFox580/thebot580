import socketio

class SocketClient:
    def __init__(self):
        self.client = socketio.Client()

        @self.client.event
        def connect():
            print(f"Sucessfully connected to {self.base_url}")

    def connect(self, url: str, transports: list[str] = []):
        self.url = url
        self.base_url = self.url.split("//")[1].split("?")[0]
        print(f"Connecting to {self.base_url}")
        if (len(transports) > 0):
            self.client.connect(url=url, transports=transports)
        else:
            self.client.connect(url=url)

    def send(self, room: str, data: dict):
        if not self.client.connected:
            self.connect(self.url)
        self.client.emit(room, data)

if __name__ == "__main__":
    client = SocketClient()
    client.send("test", {"message": "this is a test message"})
