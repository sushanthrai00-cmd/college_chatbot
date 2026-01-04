from flask import Flask, request, jsonify, render_template
import sqlite3
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, "database.db")

# ---------- HOME ----------
@app.route("/")
def home():
    return render_template("chat.html")

# ---------- CHAT ----------
@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        if not data or "message" not in data:
            return jsonify({"reply": "Invalid request"})

        user_question = data["message"].strip()
        if not user_question:
            return jsonify({"reply": "Please ask a valid question."})

        user_question_lower = user_question.lower()

        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        cursor.execute("SELECT question, answer FROM faq")
        rows = cursor.fetchall()

        # ---------- MATCH ----------
        for q, a in rows:
            if not q or not a:
                continue

            q_lower = q.lower()

            # Works for English + Kannada + Hindi
            if user_question_lower in q_lower or q_lower in user_question_lower:
                conn.close()
                return jsonify({"reply": a})

        conn.close()
        return jsonify({
            "reply": "Thanks for your question. Our team will update this information soon."
        })

    except Exception as e:
        print("SERVER ERROR:", e)
        return jsonify({"reply": "Server error. Try again."}), 500

# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)