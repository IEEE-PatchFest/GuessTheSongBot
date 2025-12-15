
import asyncio
import json
import logging
from spotify_client import SpotifyClient

# Configure logging to see what's happening
logging.basicConfig(level=logging.INFO)

async def main():
    try:
        with open("config.json") as f:
            config = json.load(f)
    except FileNotFoundError:
        print("config.json not found!")
        return

    client_id = config.get("SPOTIFY_CLIENT_ID")
    client_secret = config.get("SPOTIFY_CLIENT_SECRET")

    if not client_id or not client_secret or "YOUR_" in client_id:
        print("Please update config.json with your actual Spotify Client ID and Secret.")
        return

    client = SpotifyClient(client_id, client_secret)

    try:
        print("1. Testing Token Fetching...")
        token = await client.get_token()
        print(f"Success! Token received: {token[:10]}... (truncated)")

        print("\n2. Testing Search (using token)...")
        track = await client.search_track("Never Gonna Give You Up")
        if track:
            print(f"Found track: {track['name']} by {track['artists'][0]['name']}")
            print(f"Preview URL: {track.get('preview_url', 'N/A')}")
        else:
            print("No track found.")

        print("\n3. Testing Token Expiry & Auto-Refresh...")
        # Manually expire the token
        print("Manually invalidating token...")
        client.token = "INVALID_TOKEN"
        
        # This next request should fail with 401 ,  refresh, and succeed
        track_retry = await client.search_track("Bohemian Rhapsody")
        if track_retry:
             print(f"Found track after refresh: {track_retry['name']} by {track_retry['artists'][0]['name']}")
        else:
             print("Failed to find track after refresh.")

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(main())
