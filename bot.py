import json

import discord
from discord.ext import commands
from discord import app_commands
import random
with open("config.json") as f:
    config = json.load(f)

TOKEN = config["DISCORD_TOKEN"]
BOT_ID = config["DISCORD_BOT_ID"]

bot = commands.Bot(
    command_prefix=None,
    help_command=None,
    is_case_insensitive=True,
    intents=discord.Intents.all(),
)


@bot.event
async def on_ready():
    print("Ready!")
    synced = await bot.tree.sync()
    print(f"Synced {len(synced)} commands")

MUSIC_CATEGORIES = {
    "artist": "Artist",
    "album": "Album",
    "liked songs": "Liked songs",
    "playlist": "Playlist",
    "trending": "Trending",

}
def create_callback(self, category, name):
        async def callback(interaction: discord.Interaction):
            self.selected_category = category
            await interaction.response.edit_message(
                content=f"✅ Selected category: *{name}*",
                view=None
            )
            self.stop()
        return callback

@bot.tree.command(
    name="guess",
    description="Guess the song from the lyrics. Requires spotify oauth connection.",
)
async def guess(interaction: discord.Interaction):
    await interaction.response.send_message("To be implemented...")


bot.run(TOKEN)
