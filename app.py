import sqlite3
from datetime import datetime
from flask import Flask, request, jsonify

app = Flask(__name__)
DB_NAME = "room_data.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            temperature REAL NOT NULL,
            humidity REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "Smart Room Monitoring API is running"})


@app.route("/sensor-data", methods=["POST"])
def add_sensor_data():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid or missing JSON payload"}), 400

    temp = data.get("temperature")
    humidity = data.get("humidity")

    # Validate that both values exist and are numbers (excluding booleans)
    if (
        temp is None
        or humidity is None
        or not isinstance(temp, (int, float))
        or not isinstance(humidity, (int, float))
        or isinstance(temp, bool)
        or isinstance(humidity, bool)
    ):
        return jsonify({"error": "Temperature and humidity must be numeric"}), 400

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO sensor_readings (timestamp, temperature, humidity) VALUES (?, ?, ?)",
        (timestamp, float(temp), float(humidity)),
    )
    conn.commit()
    conn.close()

    return jsonify({
        "message": "Reading saved",
        "timestamp": timestamp,
        "temperature": temp,
        "humidity": humidity,
    }), 201


@app.route("/sensor-data", methods=["GET"])
def get_sensor_data():
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT id, timestamp, temperature, humidity FROM sensor_readings ORDER BY id DESC LIMIT 50"
    ).fetchall()
    conn.close()

    readings = [dict(row) for row in rows]
    return jsonify(readings), 200


if __name__ == "__main__":
    init_db()
    # host="0.0.0.0" allows your ESP32 to reach this server over local Wi-Fi later
    app.run(host="0.0.0.0", port=5000, debug=True)