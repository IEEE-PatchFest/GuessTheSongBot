import aiohttp
import base64
import time
import logging

_log = logging.getLogger(__name__)

class SpotifyClient:
    def __init__(self, client_id, client_secret):
        self.client_id = client_id
        self.client_secret = client_secret
        self.token = None
        self.token_expiry = 0
        self.session = None

    async def _get_session(self):
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session

    async def get_token(self):
        """Fetches a new access token using Client Credentials Flow."""
        # Check if token is still valid (60 seconds buffer added)
        if self.token and time.time() < self.token_expiry - 60:
            return self.token

        _log.info("Fetching new Spotify access token...")
        
        auth_string = f"{self.client_id}:{self.client_secret}"
        auth_b64 = base64.b64encode(auth_string.encode("utf-8")).decode("utf-8")
        
        session = await self._get_session()
        async with session.post(
            "https://accounts.spotify.com/api/token",
            headers={
                "Authorization": f"Basic {auth_b64}",
                "Content-Type": "application/x-www-form-urlencoded"
            },
            data={"grant_type": "client_credentials"}
        ) as response:
            if response.status != 200:
                text = await response.text()
                _log.error(f"Failed to get token: {response.status} - {text}")
                raise Exception(f"Failed to get Spotify token: {response.status}")
            
            data = await response.json()
            self.token = data["access_token"]
            self.token_expiry = time.time() + data["expires_in"]
            return self.token

    async def _make_request(self, method, endpoint, **kwargs):
        """Makes an API request with automatic token refresh on 401."""
        session = await self._get_session()
        token = await self.get_token()
        
        headers = kwargs.get("headers", {})
        headers["Authorization"] = f"Bearer {token}"
        kwargs["headers"] = headers

        url = f"https://api.spotify.com/v1{endpoint}"
        
        async with session.request(method, url, **kwargs) as response:
            if response.status == 401:
                _log.warning("Received 401 from Spotify. Refreshing token and retrying...")
                # Force expire token
                self.token = None 
                # Fetch new token
                token = await self.get_token()
                # Update headers with new token
                headers["Authorization"] = f"Bearer {token}"
                kwargs["headers"] = headers
                
                # Retry request
                async with session.request(method, url, **kwargs) as retry_response:
                    if retry_response.status != 200:
                         #  returning response to let caller inspect.
                         pass
                    return await retry_response.json()
            
           
            if response.status == 404:
                _log.warning(f"Resource not found: {endpoint}")
                return None
            
            if response.status == 400:
                _log.warning(f"Bad request for: {endpoint} (likely invalid ID)")
                return None
            
            try:
                return await response.json()
            except:
                _log.error("Failed to parse JSON response")
                return None

    async def search_track(self, query):
        """Search for a track by query string."""
        if not query:
            return None
        data = await self._make_request("GET", "/search", params={"q": query, "type": "track", "limit": 1})
        if data and "tracks" in data and "items" in data["tracks"]:
            items = data["tracks"]["items"]
            if items:
                return items[0]
        return None

    async def get_playlist(self, playlist_id):
        """Fetch a playlist by ID."""
        return await self._make_request("GET", f"/playlists/{playlist_id}")

    async def get_album(self, album_id):
        """Fetch an album by ID."""
        return await self._make_request("GET", f"/albums/{album_id}")

    async def get_artist(self, artist_id):
        """Fetch an artist by ID."""
        return await self._make_request("GET", f"/artists/{artist_id}")

    async def close(self):
        if self.session:
            await self.session.close()
