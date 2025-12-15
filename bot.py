import json
import discord
from discord.ext import commands
from spotify_client import SpotifyClient

with open("config.json") as f:
    config = json.load(f)

TOKEN = config["DISCORD_TOKEN"]
BOT_ID = config["DISCORD_BOT_ID"]
SPOTIFY_CLIENT_ID = config.get("SPOTIFY_CLIENT_ID")
SPOTIFY_CLIENT_SECRET = config.get("SPOTIFY_CLIENT_SECRET")

bot = commands.Bot(
    command_prefix=None,
    help_command=None,
    is_case_insensitive=True,
    intents=discord.Intents.all(),
)

spotify_client = None

@bot.event
async def on_ready():
    global spotify_client
    print("Ready!")
    if SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET and "YOUR_" not in SPOTIFY_CLIENT_ID:
        spotify_client = SpotifyClient(SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET)
        print("Spotify Client initialized.")
    else:
        print("Spotify credentials missing or default in config.json. Spotify features disabled.")
        
    synced = await bot.tree.sync()
    print(f"Synced {len(synced)} commands")


@bot.tree.command(
    name="guess",
    description="Guess the song from the lyrics. Requires spotify oauth connection.",
)
async def guess(interaction: discord.Interaction):
    if not spotify_client:
        await interaction.response.send_message("Spotify is not configured.", sensitive=True)
        return

    #  verify we can find a song.
    await interaction.response.defer()
    
    #  test search to prove connection works
    track = await spotify_client.search_track("Shape of You")
    
    if track:
        await interaction.followup.send(f"Spotify connection working! Found sample track: **{track['name']}** by **{track['artists'][0]['name']}**")
    else:
        await interaction.followup.send("Spotify connection working, but could not find sample track.")


bot.run(TOKEN)
