from flask import Flask, redirect, request, jsonify
import requests
import os
#the file is create for oauth server for issue #9 
#in order to manage the OAuth flow with Spotify
#THERE ARE CHANCES OF ERROR WHICH I AM FACING RIGHT NOW
#ISSUE 10 IS CREATED TO FIX THIS
app = Flask(__name__)

# Spotify credentials
CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")
REDIRECT_URI = "http://localhost:5000/callback"

SPOTIFY_AUTH_URL = "https://accounts.spotify.com/authorize"
SPOTIFY_TOKEN_URL = "https://accounts.spotify.com/api/token"

# In-memory store (replace with DB later)
user_tokens = {}

@app.route("/login")
def login():
    discord_id = request.args.get("discord_id")

    auth_url = (
        f"{SPOTIFY_AUTH_URL}"
        f"?client_id={CLIENT_ID}"
        f"&response_type=code"
        f"&redirect_uri={REDIRECT_URI}"
        f"&scope=user-library-read playlist-read-private"
        f"&state={discord_id}"
    )
    return redirect(auth_url)


@app.route("/callback")
def callback():
    code = request.args.get("code")
    discord_id = request.args.get("state")

    token_response = requests.post(
        SPOTIFY_TOKEN_URL,
        data={
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT_URI,
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
        },
        timeout=5,
    )

    token_data = token_response.json()
    user_tokens[discord_id] = token_data

    return "✅ Spotify account connected! You can return to Discord."

#here tried cresating the user profile bu adding the auth from the user tokens
@app.route("/token-status")
def token_status():
    discord_id = request.args.get("discord_id")
    return jsonify({"connected": discord_id in user_tokens})


if __name__ == "__main__":
    app.run(port=5000, debug=True)
SPOTIFY_ME_URL = "https://api.spotify.com/v1/me"

@app.route("/me")
def get_user_profile():
    discord_id = request.args.get("discord_id")

    if discord_id not in user_tokens:
        return jsonify({"error": "User not authenticated"}), 401

    access_token = user_tokens[discord_id]["access_token"]

    response = requests.get(
        SPOTIFY_ME_URL,
        headers={
            "Authorization": f"Bearer {access_token}"
        },
        timeout=5,
    )

    if response.status_code != 200:
        return jsonify({"error": "Failed to fetch user profile"}), 400

    return response.json()
SPOTIFY_ARTIST_ALBUMS_URL = "https://api.spotify.com/v1/artists/{artist_id}/albums"

@app.route("/artist-albums")
def get_artist_albums():
    discord_id = request.args.get("discord_id")
    artist_id = request.args.get("artist_id")

    if not discord_id or not artist_id:
        return jsonify({"error": "Missing parameters"}), 400

    if discord_id not in user_tokens:
        return jsonify({"error": "User not authenticated"}), 401

    access_token = user_tokens[discord_id]["access_token"]

    response = requests.get(
        SPOTIFY_ARTIST_ALBUMS_URL.format(artist_id=artist_id),
        headers={
            "Authorization": f"Bearer {access_token}"
        },
        params={
            "include_groups": "album,single",
            "limit": 50
        },
        timeout=5,
    )

    if response.status_code != 200:
        return jsonify({"error": "Failed to fetch albums"}), 400

    return response.json()
