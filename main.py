import time
import network # type:ignore
import socket
import dht # type:ignore
from machine import Pin # type:ignore
from umqtt.simple import MQTTClient # type:ignore

wifiName = ""
wifiPassword = ""

studentId = ""
broker = "iot.research.hamk.fi"
temp_topic = "HAMK/Fo/DHT22/" + studentId + "/temperature"
hum_topic = "HAMK/Fo/DHT22/" + studentId + "/humidity"

led = Pin("LED", Pin.OUT)

# Change Pin(21) if your DHT22 is connected to another pin
sensor = dht.DHT22(Pin(21))

# Connect to Wi-Fi if not connected yet
wifi = network.WLAN(network.STA_IF)
wifi.active(True)
if not wifi.isconnected():
    wifi.connect(wifiName, wifiPassword)
    while not wifi.isconnected():
        time.sleep(1)

ip = wifi.ifconfig()[0]
print("Connected, IP:", ip)

def web_page(status):
    html = """<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>FoCar</title>
<style>
body { font-family: Arial, sans-serif; text-align: center; margin: 40px 20px; }
button { padding: 10px 18px; font-size: 16px; background: #2196F3; color: white; border: none; border-radius: 4px; cursor: pointer; }
p { font-size: 16px; line-height: 1.5; }
</style>
</head>
<body>
<h2>Pico W - DHT22</h2>
<p>IP: """ + ip + """</p>
<p><a href="/send"><button>Send DHT22 readings</button></a></p>
<p>""" + status + """</p>
</body>
</html>
"""
    return html

addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
server = socket.socket()
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(addr)
server.listen(1)
print("Server started on port 80")

while True:
    conn, addr = server.accept()
    try:
        request = str(conn.recv(1024))
        status = ""

        if "GET /send" in request:
            sensor.measure()
            temp = sensor.temperature()
            hum = sensor.humidity()
            print("Temperature:", temp, ", Humidity:", hum)

            # Connect to the MQTT broker
            client = MQTTClient("focar_" + studentId, broker, keepalive=60)
            client.connect()
            client.publish(temp_topic, str(temp))
            client.publish(hum_topic, str(hum))
            client.disconnect()
            print("MQTT message sent")

            led.on()
            time.sleep(0.5)
            led.off()

            status = "Sent!<br>Temperature: " + str(temp) + " C<br>Humidity: " + str(hum) + " %"

        conn.send("HTTP/1.0 200 OK\r\nContent-type: text/html\r\n\r\n")
        conn.send(web_page(status))
        conn.close()
    except Exception as e:
        print("Error:", e)
        conn.close()