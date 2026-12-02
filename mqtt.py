from paho.mqtt import client # type:ignore

studentId = ""
broker = "iot.research.hamk.fi"
topic = "HAMK/Fo/DHT22/" + studentId

def on_connect(client, userdata, flags, reason_code, properties):
    print("Connected to broker")
    client.subscribe(topic)

def on_message(client, userdata, msg):
    print("Topic:", msg.topic)
    print("Message:", msg.payload.decode())

client = client.Client(client.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

client.connect(broker, 1883, 60)
client.loop_forever()