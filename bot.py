import json
import logging
import discord
from discord.ext import commands

logging.basicConfig(level=logging.INFO, format='%(asctime)s:%(levelname)s:%(name)s: %(message)s')
logger = logging.getLogger('discord')


with open("config.json") as f:
    config = json.load(f)

TOKEN = config["DISCORD_TOKEN"]
BOT_ID = config["DISCORD_BOT_ID"]


class ReplayView(discord.ui.View):
    def __init__(self, thing_type: str, thing_id: str):
        super().__init__(timeout=180.0) 
        self.thing_type = thing_type
        self.thing_id = thing_id
        logger.info(f"ReplayView initialized for Type: {thing_type}, ID: {thing_id}")

    @discord.ui.button(label="Replay", style=discord.ButtonStyle.green, emoji="🔁")
    async def replay_button_callback(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.stop()
        button.disabled = True
        
        await interaction.response.edit_message(content="Starting a new track...", view=self)

        try:
            new_track_info = await fetch_new_track(self.thing_type, self.thing_id) 
            
            await interaction.followup.send(
                content=f"New game started! Category: {self.thing_type} ({self.thing_id})",
                view=ReplayView(self.thing_type, self.thing_id) 
            )
            await interaction.delete_original_response()

        except Exception as e:
            logger.error(f"Error during replay: {e}")
            await interaction.followup.send(
                "Sorry, an error occurred while trying to replay. Try starting a new game.",
                ephemeral=True
            )

        
async def fetch_new_track(thing_type: str, thing_id: str):
    logger.info(f"Fetching new track for {thing_type} with ID: {thing_id}")
    return {"track": "New Song", "lyrics": "New lyrics..."}


bot = commands.Bot(
    command_prefix=None,
    help_command=None,
    is_case_insensitive=True,
    intents=discord.Intents.all(),
)


@bot.event
async def on_ready():
    logger.info(f'Bot connected as {bot.user}')
    logger.info("OAuth API reachability check successful (placeholder).")
    print("Ready!")
    synced = await bot.tree.sync()
    print(f"Synced {len(synced)} commands")


@bot.tree.command(
    name="guess",
    description="Guess the song from the lyrics. Requires spotify oauth connection.",
)
async def guess(interaction: discord.Interaction):
    
    mock_thing_type = "playlist"
    mock_thing_id = "spotify-playlist-id-123" 
    
    await interaction.response.send_message(
        "To be implemented... (Initial Lyrics Here)",
        view=ReplayView(thing_type=mock_thing_type, thing_id=mock_thing_id)
    )


bot.run(TOKEN)