import json
import random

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
#To add the button
class button(discord.ui.View):
    def __init__(self):
        super().__init__()

        style = random.choice([
            discord.ButtonStyle.blurple,
            discord.ButtonStyle.red,
            discord.ButtonStyle.green
        ])

        self.add_item(
            discord.ui.Button(
                label="Guess Song",
                style=style
            )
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
    await interaction.response.send_message("Click the button")
    view=button()

bot.run(TOKEN)
