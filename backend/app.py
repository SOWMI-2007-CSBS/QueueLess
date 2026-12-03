from flask import Flask, request, jsonify
from flask_cors import CORS
from database import get_connection, create_table, reset_queue
from functools import wraps
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
import os
import hmac

app = Flask(__name__)

CORS(
    app,
    resources={
        r"/*": {
            "origins": [
                "http://127.0.0.1:5500",
                "http://localhost:5500",
                "https://queueless-website.onrender.com"
            ]
        }
    },
    allow_headers=["Content-Type", "Authorization"],
    methods=["GET", "POST", "OPTIONS"]
)

create_table()

ADMIN_PASSWORD = os.environ.get("QUEUELESS_ADMIN_PASSWORD")
SECRET_KEY = os.environ.get("QUEUELESS_SECRET_KEY")

if not ADMIN_PASSWORD or not SECRET_KEY:
    raise RuntimeError(
        "Admin password and secret key must be configured!"
    )

serializer = URLSafeTimedSerializer(SECRET_KEY)
   
def admin_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):

        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Admin login required"}), 401

        token = auth_header.split(" ", 1)[1]

        try:
            data = serializer.loads(token, max_age=3600)

            if data.get("role") != "admin":
                return jsonify({"error": "Unauthorized"}), 403

        except (BadSignature, SignatureExpired):
            return jsonify({"error": "Session expired. Login again."}), 401

        return func(*args, **kwargs)

    return wrapper

@app.route("/")
def home():
    return jsonify({
        "project": "QueueLess",
        "message": "Backend is Running!",
        "status": "Success"
    })

@app.route("/admin-login", methods=["POST"])
def admin_login():

    data = request.get_json(silent=True) or {}
    password = data.get("password", "")

    if not isinstance(password, str) or not password:
        return jsonify({
            "error": "Please enter a valid password"
        }), 400

    if not ADMIN_PASSWORD:
        return jsonify({
            "error": "Admin password is not configured"
        }), 500

    if not hmac.compare_digest(password, ADMIN_PASSWORD):
        return jsonify({
            "error": "Incorrect password"
        }), 401

    token = serializer.dumps({"role": "admin"})

    return jsonify({
        "message": "Admin login successful!",
        "token": token
    })
@app.route("/status")
def status():
    return jsonify({
        "system": "QueueLess",
        "status": "Active"
    })


@app.route("/register", methods=["POST"])
def register():

    data = request.get_json(silent=True) or {}
    name = data.get("name", "").strip()

    if not name:
        return jsonify({"error": "Customer name is required"}), 400

    conn = get_connection()

    try:
        last_token = conn.execute(
            "SELECT MAX(token) FROM queue"
        ).fetchone()[0]

        token = (last_token or 0) + 1

        conn.execute(
            "INSERT INTO queue (name, token) VALUES (?, ?)",
            (name, token)
        )

        conn.commit()

        return jsonify({
            "message": "Token generated successfully!",
            "customer": name,
            "token": token,
            "status": "Waiting"
        })

    finally:
        conn.close()


@app.route("/queue", methods=["GET"])
@admin_required
def get_queue():

    conn = get_connection()

    try:
        rows = conn.execute(
            "SELECT * FROM queue ORDER BY token ASC"
        ).fetchall()

        queue_list = []

        for row in rows:
            queue_list.append({
                "id": row["id"],
                "name": row["name"],
                "token": row["token"],
                "status": row["status"]
            })

        return jsonify(queue_list)

    finally:
        conn.close()



@app.route("/call-next", methods=["POST"])
@admin_required
def call_next():

    conn = get_connection()

    try:
        current = conn.execute(
            "SELECT * FROM queue WHERE status = 'Waiting' ORDER BY token ASC LIMIT 1"
        ).fetchone()

        if current is None:
            return jsonify({
                "message": "No customers waiting!"
            }), 404

        # Complete the previous customer
        conn.execute(
            "UPDATE queue SET status = 'Completed' WHERE status = 'Serving'"
        )

        # Call the next customer
        conn.execute(
            "UPDATE queue SET status = 'Serving' WHERE id = ?",
            (current["id"],)
        )

        conn.commit()

        return jsonify({
            "message": "Customer called successfully!",
            "token": current["token"],
            "name": current["name"],
            "status": "Serving"
        })

    finally:
        conn.close()



@app.route("/track/<int:token>", methods=["GET"])
def track_token(token):

    conn = get_connection()

    try:
        customer = conn.execute(
            "SELECT * FROM queue WHERE token = ?",
            (token,)
        ).fetchone()

        if customer is None:
            return jsonify({
                "error": "Token not found!"
            }), 404

        serving = conn.execute(
            "SELECT token FROM queue WHERE status = 'Serving' LIMIT 1"
        ).fetchone()

        ahead = 0

        if customer["status"] == "Waiting":
            ahead = conn.execute(
                "SELECT COUNT(*) FROM queue WHERE status = 'Waiting' AND token < ?",
                (token,)
            ).fetchone()[0]

        return jsonify({
            "token": customer["token"],
            "name": customer["name"],
            "status": customer["status"],
            "people_ahead": ahead,
            "currently_serving": serving["token"] if serving else None
        })

    finally:
        conn.close()
@app.route("/reset-queue", methods=["POST"])
@admin_required
def reset_queue_api():
    try:
        reset_queue()

        return jsonify({
            "message": "Queue reset successfully!",
            "status": "Success"
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

@app.route("/history", methods=["GET"])
@admin_required
def get_history():

    conn = get_connection()

    try:
        rows = conn.execute(
            "SELECT * FROM queue_history ORDER BY id ASC"
        ).fetchall()

        history_list = []

        for row in rows:
            history_list.append({
                "id": row["id"],
                "name": row["name"],
                "token": row["token"],
                "status": row["status"],
                "created_at": row["created_at"]
            })

        return jsonify(history_list)

    finally:
        conn.close()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
