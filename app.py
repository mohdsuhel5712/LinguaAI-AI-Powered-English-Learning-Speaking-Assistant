
import os
from flask import Flask, render_template, request, jsonify ,session,redirect,url_for
import logging

from config import Config
from model.ai_brain import AILearningBrain

# -------- learning route -----------
from learning.routes import learning_bp
import psycopg2
from werkzeug.security import generate_password_hash,check_password_hash
# database connection

def get_db_connection():
    return psycopg2.connect(
        host='localhost',
        database='fluencyai',
        user='postgres',
        password=os.getenv("PGPASSWORD","Mdsuhail@123"),
        port=5432
    )
# --------------------------------------------------
# 1. FLASK APPLICATION
# --------------------------------------------------

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY
app.register_blueprint(learning_bp)

logging.basicConfig(level=logging.INFO)

print("Initializing LinguaAI Central AI Brain...")

# Initialize AI Brain only once.
ai_brain = AILearningBrain()


# ==========================================
# REGISTRATION PAGE + API
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "GET":
        return render_template("register.html")

    data = request.get_json(silent=True) or request.form

    username = data.get("username", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    full_name = data.get("full_name", "").strip()

    if not all([username, email, password, full_name]):
        return render_template(
            "register.html",
            error="Please fill in all fields."
        ), 400

    if len(password) < 8:
        return render_template(
            "register.html",
            error="Password must contain at least 8 characters."
        ), 400

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:

                cur.execute("""
                    INSERT INTO registration
                    (username, email, password_hash)
                    VALUES (%s, %s, %s)
                    RETURNING id
                """, (
                    username,
                    email,
                    generate_password_hash(password)
                ))

                user_id = cur.fetchone()[0]

                cur.execute("""
                    INSERT INTO login (user_id, full_name)
                    VALUES (%s, %s)
                """, (user_id, full_name))

        if request.is_json:
            return jsonify({
                "success": True,
                "message": "Registration successful!",
                "user_id": user_id
            }), 201

        return redirect(url_for("user_login", registered=1))

    except psycopg2.errors.UniqueViolation:
        return render_template(
            "register.html",
            error="This email is already registered."
        ), 409

    except psycopg2.Error:
        app.logger.exception("Registration error")
        return render_template(
            "register.html",
            error="Something went wrong. Please try again."
        ), 500

# ==========================================
# LOGIN PAGE + API
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def user_login():

    if request.method == "GET":
        return render_template("login.html")

    data = request.get_json(silent=True) or request.form

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return render_template(
            "login.html",
            error="Email and password are required."
        ), 400

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:

                cur.execute("""
                    SELECT r.id, r.username, r.email,
                           r.password_hash, l.full_name
                    FROM registration r
                    LEFT JOIN login l ON r.id = l.user_id
                    WHERE r.email = %s
                """, (email,))

                user = cur.fetchone()

        if not user or not check_password_hash(user[3], password):

            return render_template(
                "login.html",
                error="Invalid email or password."
            ), 401

        session.clear()
        session["user_id"] = user[0]

        if request.is_json:
            return jsonify({
                "success": True,
                "message": "Login successful!",
                "user": {
                    "id": user[0],
                    "username": user[1],
                    "email": user[2],
                    "full_name": user[4]
                }
            }), 200

        return redirect("/")

    except psycopg2.Error:
        app.logger.exception("Login error")
        return render_template(
            "login.html",
            error="Unable to connect to the database."
        ), 500

# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout", methods=["POST"])
def logout():

    session.clear()
    return jsonify({"success": True, "message": "Logout successful"})


# --------------------------------------------------
# 2. HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")

# --------------------------------------------------
# 3. REGISTRATION  ROUTE
# --------------------------------------------------

        
        
        
        
    

# --------------------------------------------------
# 3. CHAT API
# --------------------------------------------------

@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON request."
        }), 400

    user_message = data.get("message", "")

    if not isinstance(user_message, str) or not user_message.strip():
        return jsonify({
            "error": "Please enter a message."
        }), 400

    user_message = user_message.strip()

    try:

        # Retrieve conversation history
        history = session.get("conversation_history", [])

        if not isinstance(history, list):
            history = []

        # Retrieve learner profile
        learner_profile = session.get(
            "learner_profile",
            {
                "level": Config.DEFAULT_LEVEL,
                "goals": "Improve English communication skills."
            }
        )

        # Generate AI response
        result = ai_brain.generate_response(
            message=user_message,
            history=history,
            learner_profile=learner_profile
        )

        provider = result.get("provider", "unknown")

        # Only accept Groq responses for this website.
        if provider != "groq":

            logging.error(
                "Groq unavailable. Actual provider: %s",
                provider
            )

            return jsonify({
                "error": (
                    "Groq AI is unavailable. "
                    "Please check the Flask terminal."
                ),
                "provider": provider
            }), 503

        # Validate AI response
        if not isinstance(result.get("message"), str):
            raise ValueError("Invalid AI response format.")

        # Save conversation history
        history.append({
            "role": "user",
            "content": user_message
        })

        history.append({
            "role": "assistant",
            "content": result["message"]
        })

        session["conversation_history"] = (
            history[-Config.MAX_CONVERSATION_HISTORY:]
        )

        session.modified = True

        # Return structured response
        response_data = {

            "response": result.get("message", ""),

            "intent": result.get("intent", ""),

            "correction": result.get(
                "correction",
                {}
            ),

            "vocabulary_suggestion": result.get(
                "vocabulary_suggestion",
                {}
            ),

            "follow_up_question": result.get(
                "follow_up_question",
                ""
            ),

            "encouragement": result.get(
                "encouragement",
                ""
            ),

            "level": result.get(
                "level",
                Config.DEFAULT_LEVEL
            ),

            "provider": provider
        }

        logging.info(
            "LinguaAI response generated successfully using %s",
            provider
        )

        return jsonify(response_data)

    except Exception:

        logging.exception(
            "LinguaAI chat generation failed."
        )

        return jsonify({
            "error": "Sorry, LinguaAI could not generate a response."
        }), 500


# --------------------------------------------------
# 4. CLEAR CONVERSATION
# --------------------------------------------------

@app.route("/api/chat/reset", methods=["POST"])
def reset_chat():

    session.pop("conversation_history", None)

    return jsonify({
        "message": "Conversation history cleared successfully."
    })


# --------------------------------------------------
# 5. RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    app.run(
        debug=True
    )
