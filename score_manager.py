import json
import os
from flask import Blueprint, request, jsonify

score_bp = Blueprint("score_manager", __name__)

# JSON file to store scores
SCORE_FILE = "scores.json"

# Load scores from file
def load_scores():
    if os.path.exists(SCORE_FILE):
        with open(SCORE_FILE, "r") as file:
            try:
                return json.load(file)  # Load as a list
            except json.JSONDecodeError:
                return []  # Return empty list if JSON is corrupted
    return []

# Save scores to file
def save_scores(scores):
    with open(SCORE_FILE, "w") as file:
        json.dump(scores, file, indent=4)

@score_bp.route('/update_score', methods=['POST'])
def update_score():
    data = request.json
    player_name = data.get('player', 'Guest')
    points = data.get('points', 0)

    # Load current scores
    player_scores = load_scores()

    # Find the player in the list
    player_found = False
    for entry in player_scores:
        if entry["name"] == player_name:
            entry["score"] += points  # Update existing score
            player_found = True
            break

    # If player not found, add a new entry
    if not player_found:
        player_scores.append({"name": player_name, "score": points, "date": "2025-03-03"})

    # Save updated scores
    save_scores(player_scores)

    # Return the updated score
    total_score = next((entry["score"] for entry in player_scores if entry["name"] == player_name), points)
    return jsonify({"message": "Score updated", "total_score": total_score})

@score_bp.route('/get_score', methods=['GET'])
def get_score():
    player_name = request.args.get('player', 'Guest')

    # Load scores.json
    player_scores = load_scores()

    # Find the player's score (default to 0 if not found)
    score_entry = next((entry for entry in player_scores if entry["name"] == player_name), None)
    score = score_entry["score"] if score_entry else 0

    return jsonify({"total_score": score})

@score_bp.route('/register_player', methods=['POST'])
def register_player():
    data = request.json
    player_name = data.get('player', 'Guest')

    # Load current scores
    player_scores = load_scores()

    # Check if the player already exists
    player_exists = any(entry["name"] == player_name for entry in player_scores)

    if not player_exists:
        # Add the new player with an initial score of 0
        player_scores.append({"name": player_name, "score": 0, "date": "2025-03-03"})
        save_scores(player_scores)
        return jsonify({"message": "Player registered", "player": player_name})
    else:
        return jsonify({"message": "Player already exists", "player": player_name})