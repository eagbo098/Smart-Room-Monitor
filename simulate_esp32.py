import json
import urllib.request

URL = "http://127.0.0.1:5000/sensor-data"

sample_readings = [
    {"temperature": 22.4, "humidity": 41.0},
    {"temperature": 22.8, "humidity": 40.5},
    {"temperature": 23.1, "humidity": 39.8},
]

for reading in sample_readings:
    data = json.dumps(reading).encode("utf-8")
    req = urllib.request.Request(
        URL, data=data, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req) as response:
        print(response.status, response.read().decode("utf-8"))