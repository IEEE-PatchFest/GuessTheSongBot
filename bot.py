import json
import random
import requests #added for the issue 8
import discord
from discord.ext import commands

with open("config.json") as f:
    config = json.load(f)
#i have the api call function here
#the api thing wasnt working so i wasnt getting the token api due to some unknown error so i have added the sample thing here 
#my solution here implements the basic ideas.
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


# for issue #6 adding placeholder content
class SecureView(discord.ui.View):
    # THIS FUNction is used here to ensure user can interact with only their view

    def __init__(self, user: discord.User, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.hints_used = 0
        self.guesses = 0  # counter for guesses per song for error 7git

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

#the button option added as the issue #5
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
    await interaction.response.send_message(
        "Guessing UI (demo):",
        view=RandomView(interaction.user),
    )


bot.run(TOKEN)
#MADE changes for issue 9 in order to manage oauth flow with spotify
@bot.tree.command(name="login", description="Connect your Spotify account")
async def login(interaction: discord.Interaction):
    oauth_url = f"http://localhost:5000/login?discord_id={interaction.user.id}"

    await interaction.response.send_message(
        f"🔐 Click below to connect your Spotify account:\n{oauth_url}",
        ephemeral=True,
    )
#this has been added to solve the issue #11 of fetching the artist from spotify

S@bot.tree.command(
    name="artist_albums",
    description="Fetch all albums of a Spotify artist",
)
async def artist_albums(
    interaction: discord.Interaction,
    artist_id: str,
):
    albums = fetch_artist_albums(interaction.user.id, artist_id)

    if not albums:
        await interaction.response.send_message(
            "❌ Unable to fetch albums. Make sure you are logged in.",
            ephemeral=True,
        )
        return

    album_names = [album["name"] for album in albums[:10]]

    await interaction.response.send_message(
        "🎵 **Artist Albums:**\n" + "\n".join(album_names),
        ephemeral=True,
    )
