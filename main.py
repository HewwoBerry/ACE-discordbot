import os
import discord

from dotenv import load_dotenv

from discord import app_commands
from discord.ext import commands

# grab bot details
load_dotenv()
TOKEN = str(os.getenv("DISCORD_TOKEN"))
GUILD_ID = int(os.getenv("GUILD_ID")) # type: ignore

# intents and discord api settings
intents = discord.Intents.default()
intents.message_content = True
intents.messages = True

bot = commands.Bot(command_prefix="!", intents=intents)

# on ready event. Syncs cmds to test guild
@bot.event
async def on_ready():
    GUILD = discord.Object(id=GUILD_ID)
    bot.tree.copy_global_to(guild=GUILD)
    await bot.tree.sync(guild=GUILD)
    print(f"Bot logged in: {bot.user}")











bot.run(TOKEN)