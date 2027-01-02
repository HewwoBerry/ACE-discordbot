import discord
from discord.ext import commands
from discord import app_commands
from discord import ui

from config_manager import ConfigManager
config = ConfigManager("config.yaml")

banner_file = discord.File("assets/banner_noshine_600_2.png", filename="banner.png", description="A.C.E Builds Banner")

class Panel(ui.LayoutView):
    def __init__(self, bot: commands.Bot) -> None:
        super().__init__(timeout=None)     
        self.bot = bot

        self.build_ui()

    def build_ui(self):
        container = ui.Container(
            # ui.TextDisplay("# A.C.E Builds"),
            # ui.MediaGallery(discord.MediaGalleryItem(media="attachment://banner.png", description="A.C.E Builds Banner"),),
            ui.TextDisplay("**We, A.C.E Builds, are a Minecraft building group dedicated to bringing your ideas and dreams to life. " \
            "Our team works alongside people, businesses, and content creators to turn their concepts and ideas into carefully designed and crafted, highly detailed Minecraft creations.**" \
            ""),
            ui.TextDisplay("_Whether you're looking to commission a build, learn more about our services, or explore our assets, we're here to help turn your idea to a build every step of the way!_"),
            ui.Separator(),
            InfoButtons()

        )
        # container.accent_colour = discord.Colour.purple()
        self.add_item(container)

class InfoButtons(ui.ActionRow):
    @ui.button(label="Placeholder", style=discord.ButtonStyle.secondary, custom_id="information:placeholder")
    async def placeholder_button(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_message("This is a placeholder button.", ephemeral=True)

    @ui.button(label="Placeholder", style=discord.ButtonStyle.secondary, custom_id="information:placeholder2")
    async def placeholder_button2(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_message("This is a placeholder button.", ephemeral=True)

    @ui.button(label="Placeholder", style=discord.ButtonStyle.secondary, custom_id="information:placeholder3")
    async def placeholder_button3(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_message("This is a placeholder button.", ephemeral=True)

    @ui.button(label="Placeholder", style=discord.ButtonStyle.secondary, custom_id="information:placeholder4")
    async def placeholder_button4(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_message("This is a placeholder button.", ephemeral=True)

# ------ COG -------

class information(commands.Cog):

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def cog_unload(self):
        pass

    @commands.command(name="send-info")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def send_info(self, ctx: commands.Context):
        await ctx.send(view=Panel(self.bot), file=banner_file)
        

async def setup(bot: commands.Bot):
    await bot.add_cog(information(bot))