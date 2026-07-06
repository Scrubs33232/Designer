import os  ##python pinterest-bot\bot.py to run it
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

from pinterest_client import PinterestClient

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
PINTEREST_EMAIL = os.getenv("PINTEREST_EMAIL")
PINTEREST_PASSWORD = os.getenv("PINTEREST_PASSWORD")

MAX_RESULTS = 10
DEFAULT_RESULTS = 3

intents = discord.Intents.default()


class PfpBannerBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.pinterest = PinterestClient(PINTEREST_EMAIL, PINTEREST_PASSWORD)

    async def setup_hook(self):
        # Global sync means these commands work in every server/channel
        # the bot has been added to, not just one specific channel.
        await self.tree.sync()


bot = PfpBannerBot()


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")
    print("Slash commands are synced globally.")


async def deliver_images(interaction: discord.Interaction, style: str, count: int, kind: str, query: str):
    try:
        urls = await bot.pinterest.search_image_urls(query, count)
    except Exception as e:
        await interaction.followup.send(
            f"Something went wrong talking to Pinterest: `{e}`"
        )
        return

    if not urls:
        await interaction.followup.send(
            f"Couldn't find any {kind} for style **{style}**. Try a different search term."
        )
        return

    embeds = []
    for url in urls:
        embed = discord.Embed(title=f"{kind.capitalize()} \u2014 {style}")
        embed.set_image(url=url)
        embeds.append(embed)

    # Discord caps messages at 10 embeds each
    for i in range(0, len(embeds), 10):
        await interaction.followup.send(embeds=embeds[i:i + 10])


@bot.tree.command(name="findpfp", description="Find random profile pictures by style from Pinterest")
@app_commands.describe(
    style="The style/aesthetic you want (e.g. 'anime', 'minimalist', 'dark aesthetic')",
    count=f"How many pfps to send (1-{MAX_RESULTS})",
)
async def findpfp(
    interaction: discord.Interaction,
    style: str,
    count: app_commands.Range[int, 1, MAX_RESULTS] = DEFAULT_RESULTS,
):
    await interaction.response.defer(thinking=True)
    query = f"{style} pfp aesthetic"
    await deliver_images(interaction, style, count, "pfp", query)


@bot.tree.command(name="findbanners", description="Find random banners by style from Pinterest")
@app_commands.describe(
    style="The style/aesthetic you want (e.g. 'gaming', 'vaporwave', 'nature')",
    count=f"How many banners to send (1-{MAX_RESULTS})",
)
async def findbanners(
    interaction: discord.Interaction,
    style: str,
    count: app_commands.Range[int, 1, MAX_RESULTS] = DEFAULT_RESULTS,
):
    await interaction.response.defer(thinking=True)
    query = f"{style} banner header aesthetic"
    await deliver_images(interaction, style, count, "banner", query)


if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)
