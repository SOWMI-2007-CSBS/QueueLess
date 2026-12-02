
from flask import Flask, request, jsonify
from flask_cors import CORS
from database import get_connection, create_table, reset_queue

app = Flask(__name__)
CORS(app)

create_table()


@app.route("/")
def home():
    return jsonify({
        "project": "QueueLess",
        "message": "Backend is Running!",
        "status": "Success"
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
