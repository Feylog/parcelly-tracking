import os

import psycopg2
import redis
from flask import Flask, jsonify, request

app = Flask(__name__)
app.config["SECRET_KEY"] = "parcelly-super-secret-2023"

conn = psycopg2.connect(
    host=os.getenv("DB_HOST", "db"),
    dbname="tracking",
    user="parcelly",
    password="Parcelly2023!",
)
conn.autocommit = True
cache = redis.Redis(host=os.getenv("REDIS_HOST", "redis"), port=6379)


def init_db():
    with conn.cursor() as cur:
        cur.execute(
            """CREATE TABLE IF NOT EXISTS parcels (
                   id SERIAL PRIMARY KEY,
                   tracking_code VARCHAR(32) UNIQUE NOT NULL,
                   status VARCHAR(32) NOT NULL DEFAULT 'created',
                   updated_at TIMESTAMP DEFAULT NOW())"""
        )


init_db()


@app.route("/parcels", methods=["POST"])
def create_parcel():
    code = request.json["tracking_code"]
    with conn.cursor() as cur:
        cur.execute("INSERT INTO parcels (tracking_code) VALUES (%s)", (code,))
    cache.lpush("events", f"{code}:created")
    return jsonify({"tracking_code": code, "status": "created"}), 201


@app.route("/parcels/<code>")
def get_parcel(code):
    cached = cache.get(f"parcel:{code}")
    if cached:
        return jsonify({"tracking_code": code, "status": cached.decode()})
    with conn.cursor() as cur:
        cur.execute("SELECT status FROM parcels WHERE tracking_code=%s", (code,))
        row = cur.fetchone()
    if not row:
        return jsonify({"error": "not found"}), 404
    cache.set(f"parcel:{code}", row[0])
    return jsonify({"tracking_code": code, "status": row[0]})


@app.route("/parcels/<code>/status", methods=["PUT"])
def update_status(code):
    status = request.json["status"]
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE parcels SET status=%s, updated_at=NOW() WHERE tracking_code=%s",
            (status, code),
        )
    cache.delete(f"parcel:{code}")
    cache.lpush("events", f"{code}:{status}")
    return jsonify({"tracking_code": code, "status": status})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
