import json
import textwrap

import discord
from discord.ext import commands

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


@bot.tree.command(
    name="guess",
    description="Guess the song from the lyrics. Requires spotify oauth connection.",
)
async def guess(interaction: discord.Interaction):
    description = textwrap.dedent(
        """
        Select a category to start guessing!

        - **Artist**: Guess songs from a specific artist.
        - **Album**: Guess songs from a specific album.
        - **Liked Songs**: Guess from your liked songs on Spotify.
        - **Playlist**: Guess songs from one of your playlists.
        - **Trending Songs**: Guess from currently trending songs.
        """
    )
    embed = discord.Embed(
        title="🎵 Guess The Song 🎵",
        description=description.strip(),
        color=discord.Color.green(),
    )
    await interaction.response.send_message(embed=embed)


bot.run(TOKEN)
