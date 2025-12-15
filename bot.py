import json

import random
import requests 
import discord
from discord.ext import commands

with open("config.json") as f:
    config = json.load(f)
SPOTIFY_OAUTH_API = "https://accounts.spotify.com/api/token"

def check_oauth_api_reachability():
    try:
        response = requests.get(SPOTIFY_OAUTH_API, timeout=5)
        if response.status_code == 200:
            print("[STARTUP] Spotify OAuth API is reachable.")
        else:
            print(
                f"[STARTUP] Spotify OAuth API reachable but returned status {response.status_code}."
            )
    except requests.exceptions.RequestException as e:
        print(f"[STARTUP] Spotify OAuth API is NOT reachable: {e}")



class SecureView(discord.ui.View):
    def __init__(self, user: discord.User, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.hints_used = 0
        self.guesses = 0 
    async def interaction_check(self, interaction: discord.Interaction) -> bool:

        if interaction.user.id != self.user.id:
            await interaction.response.send_message(
                f"Only <@{self.user.id}> can interact with this.",
                ephemeral=True,
            )
            return False
        return True

    def use_hint(self) -> None:
        self.hints_used += 1

    def use_guess(self) -> None:
        self.guesses += 1


def random_button_style() -> discord.ButtonStyle:
    return random.choice(
        [discord.ButtonStyle.blurple, discord.ButtonStyle.red, discord.ButtonStyle.green]
    )

class RandomButton(discord.ui.Button):
    def __init__(self, label: str):
        super().__init__(label=label, style=random_button_style())

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_message(f"You clicked {self.label}", ephemeral=True)


class RandomView(SecureView):
    def __init__(self, user: discord.User):
        super().__init__(user)
        for i in range(3):
            self.add_item(RandomButton(label=f"Option {i+1}"))


TOKEN = config["DISCORD_TOKEN"]
BOT_ID = config["DISCORD_BOT_ID"]

async def guess(interaction: discord.Interaction):
    await interaction.response.send_message("To be implemented...")
    await interaction.response.send_message(
        "Guessing UI (demo):",
        view=RandomView(interaction.user),
    )


bot.run(TOKEN)
@bot.tree.command(name="login", description="Connect your Spotify account")
async def login(interaction: discord.Interaction):
    oauth_url = f"http://localhost:5000/login?discord_id={interaction.user.id}"

    await interaction.response.send_message(
        f"🔐 Click below to connect your Spotify account:\n{oauth_url}",
        ephemeral=True,
    )
