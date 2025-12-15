import json
import random

import discord
from discord.ext import commands
from discord.ui import Button, View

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


class GuessButton(Button):
    def __init__(self, *, style: discord.ButtonStyle, label: str):
        super().__init__(style=style, label=label)

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_message(f"You guessed {self.label}!", ephemeral=True)

        for child in self.view.children:
            child.disabled = True
        await interaction.message.edit(view=self.view)
        self.view.stop()


class GuessView(View):
    def __init__(self):
        super().__init__(timeout=180)
        choices = ["Song A", "Song B", "Song C", "Song D"]

        button_styles = [
            discord.ButtonStyle.blurple,
            discord.ButtonStyle.red,
            discord.ButtonStyle.green,
        ]

        for choice in choices:
            self.add_item(
                GuessButton(label=choice, style=random.choice(button_styles))
            )


@bot.tree.command(
    name="guess",
    description="Guess the song from the lyrics. Requires spotify oauth connection.",
)
async def guess(interaction: discord.Interaction):
    view = GuessView()
    await interaction.response.send_message("Here are the lyrics... guess the song!", view=view)


bot.run(TOKEN)
