import os
import asyncio
import logging
import signal

import discord

from config_manager import ConfigManager

from dotenv import load_dotenv
from discord.ext import commands

# Grab bot details
load_dotenv()
config = ConfigManager("config.yaml")

TOKEN = str(os.getenv("DISCORD_TOKEN"))
GUILD_ID = int(os.getenv("GUILD_ID")) # pyright: ignore[reportArgumentType]
developer_user_id = config.get_value("developer_id", None)

# How long (seconds) the "bot is going down" DMs may take before we shut down anyway.
# Keep this BELOW Docker's stop grace period (10s by default, see stop_grace_period in compose.yml).
SHUTDOWN_TIMEOUT = 20

log = logging.getLogger("acebot")

# Intents and Discord API settings
intents = discord.Intents.default()
intents.message_content = True
intents.messages = True
intents.members = True
intents.moderation = True



class Bot(commands.Bot):
    _closing = False

    async def setup_hook(self):
        # Load cogs
        await self.load_extension("modules.information")

        guild = discord.Object(id=int(GUILD_ID))
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)

    

    async def close(self):
        """Every shutdown goes through here: /stop, Ctrl-C, and Docker/Portainer stop (SIGTERM)."""
        if self._closing:
            return
        self._closing = True

        # Put closing code here, e.g. send a DM to the developer that the bot is shutting down.

        await super().close()

    async def starting_stuff(self):
        # Put startup code here, e.g. send a DM to the developer that the bot has started.
        pass

bot = Bot(command_prefix="!", intents=intents)


@bot.tree.command(name="ping", description="Check if the bot is alive")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message(f"Pong! {round(bot.latency * 1000)}ms", ephemeral=True)


@bot.hybrid_command(name="stop", description="Shut down the bot")
async def stop(ctx: commands.Context):
    if not await ctx.bot.is_owner(ctx.author) or not ctx.author.guild_permissions.administrator:
        return

    await ctx.send("Shutting down...")
    await bot.close()


@bot.event
async def on_ready():

    print(f"Bot logged in: {bot.user}")

    # try:
    #     developer = await bot.fetch_user(developer_user_id)
    #     await developer.send("The Bot has started")
    # except discord.Forbidden:
    #     print("Could not send DM. The user might have DMs disabled or the bot doesn't share a server with them.")
    # except discord.HTTPException:
    #     print("An error occurred while trying to fetch or message the user.")

    await bot.starting_stuff()


async def main():
    if not TOKEN:
        raise RuntimeError("Set the Discord token.")
    if not GUILD_ID:
        raise RuntimeError("Set the guild ID.")

    # bot.run() used to set up logging for us; we start the bot ourselves now, so do it here.
    discord.utils.setup_logging()

    # Docker/Portainer "Stop", "Restart" and "Recreate" send SIGTERM. Python ignores SIGTERM unless
    # we handle it, so turn it (and Ctrl-C) into a normal graceful bot.close().
    loop = asyncio.get_running_loop()
    tasks: set[asyncio.Task] = set()

    def request_shutdown():
        task = loop.create_task(bot.close())
        tasks.add(task)
        task.add_done_callback(tasks.discard)

    for sig in (signal.SIGTERM, signal.SIGINT):
        try:
            loop.add_signal_handler(sig, request_shutdown)
        except NotImplementedError:  # Windows has no add_signal_handler
            pass

    async with bot:
        await bot.start(TOKEN)


if __name__ == "__main__":
    asyncio.run(main())