from flask import Flask, render_template, jsonify  # ✅ Import jsonify
import json  # ✅ Import json
import Executor2
import Spelling
import Guess  # Import Guess the Letter
from score_manager import score_bp  # Import Score Blueprint
from camera_manager import camera_manager  # Import shared camera manager

# Initialize Flask App
app = Flask(__name__, template_folder="templates", static_folder="static")

# Register Blueprints
app.register_blueprint(Executor2.executor_bp)
app.register_blueprint(Spelling.spelling_bp)
app.register_blueprint(Guess.guess_bp)  # Register Guess the Letter
app.register_blueprint(score_bp)  # Register Score Manager

# Define Routes
@app.route("/")
def home():
    return render_template("Main.html") 

@app.route("/greet")
def greet():
    return render_template("Greet.html") 

@app.route("/minigames")
def minigames():
    return render_template("Minigames.html") 

@app.route("/leaderboard")
def leaderboard():
    return render_template("leaderboard.html") 

@app.route("/about")
def about():
    return render_template("About.html") 

@app.route("/spelling") 
def spelling_game():
    return render_template("Minigames/Spelling.html")

@app.route("/guess")
def guess_game():
    return render_template("Minigames/Guess.html")  # Make sure Guess.html exists!

@app.route('/get_leaderboard')
def get_leaderboard():
    try:
        with open("scores.json", "r") as file:
            scores = json.load(file)  # Load scores as a list

        # Sort the leaderboard by score (descending)
        leaderboard = sorted(scores, key=lambda x: x["score"], reverse=True)

        return jsonify(leaderboard)
    except Exception as e:
        return jsonify({"error": str(e)})

# Run Server
if __name__ == "__main__":
    print("✅ Running Flask server...")

    try:
        app.run(host="127.0.0.1", port=5001, debug=True)
    except SystemExit:
        print("🚨 Flask exited unexpectedly!")
    finally:
        print("🛑 Releasing camera before exit...")
        camera_manager.release_camera()
