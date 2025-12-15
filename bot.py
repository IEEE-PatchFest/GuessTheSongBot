import json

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


class GameView(discord.ui.View):
    def __init__(self, thing_type: str, thing_id: str):
        super().__init__()
        self.thing_type = thing_type
        self.thing_id = thing_id

    @discord.ui.button(label="Replay", style=discord.ButtonStyle.primary)
    async def replay(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(
            f"Replaying {self.thing_type} {self.thing_id}...",
            view=GameView(self.thing_type, self.thing_id),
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
    thing_type = "genre"
    thing_id = "pop"
    await interaction.response.send_message("To be implemented...", view=GameView(thing_type, thing_id))


bot.run(TOKEN)
