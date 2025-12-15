import discord

class GameView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.hints_used = 0

    @discord.ui.button(label="Hint", style=discord.ButtonStyle.secondary, custom_id="hint_button")
    async def hint_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.hints_used += 1
        await interaction.response.send_message(
            f"Hint used! Total hints used: {self.hints_used} (Content coming soon)",
            ephemeral=True
        )
