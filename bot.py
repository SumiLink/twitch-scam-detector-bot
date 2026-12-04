import re
from twitchio.ext import commands
from dotenv import load_dotenv
import os
from datetime import datetime

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = "momosumiii"

# Scam pattern detection (URLs + certain keywords)
scam_pattern = re.compile(
    r"(free\s+bits|giveaway|http[s]?://\S+|claim\s+prize|click\s+here)",
    re.IGNORECASE
)

# Track offenses per user
user_offenses = {}  # {username: offense_count}


def log_offense(username, message, action):
    """Write an entry to scam_log.txt"""
    with open("scam_log.txt", "a", encoding="utf-8") as f:
        f.write(
            f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] "
            f"User: {username} | Action: {action} | Message: {message}\n"
        )


class Bot(commands.Bot):
    def __init__(self):
        super().__init__(
            token=BOT_TOKEN,
            prefix="!",
            initial_channels=[CHANNEL]
        )

    async def event_ready(self):
        print(f"✅ Logged in as | {self.nick}")

    async def event_message(self, message):
        # Ignore system/anonymous messages
        if not message.author:
            return

        username = message.author.name.lower()

        # Ignore bot's own messages
        if username == self.nick.lower():
            return

        # Scam detection
        if scam_pattern.search(message.content):
            offenses = user_offenses.get(username, 0) + 1
            user_offenses[username] = offenses

            print(f"⚠️ Scam detected in {username}'s message: {message.content}")
            await self.handle_offense(message, offenses)
            return  # don’t process as normal message if scam detected

        # Process commands
        await self.handle_commands(message)

    async def handle_offense(self, message, offenses):
        username = message.author.name
        content = message.content

        if offenses == 1:
            action = "Warning"
            await message.channel.send(
                f"⚠️ @{username}, this looks suspicious. Please stop."
            )

        elif offenses == 2:
            action = "Timeout (10s)"
            await message.channel.send(
                f"⏱️ @{username}, you have been timed out for repeated suspicious messages."
            )
            # Timeout for 10s (Twitch requires moderation perms)
            await message.channel.timeout(username, duration=10)

        elif offenses >= 3:
            action = "Ban"
            await message.channel.send(
                f"🚨 @{username} has been banned for repeated scam attempts!"
            )
            await message.channel.ban(username)

        # Log the action to file
        log_offense(username, content, action)

    @commands.command(name="trust")
    async def trust_command(self, ctx: commands.Context):
        """Check a user's offense count"""
        parts = ctx.message.content.split(" ")
        username = parts[1] if len(parts) > 1 else ctx.author.name
        offenses = user_offenses.get(username.lower(), 0)
        await ctx.send(f"👤 @{username} has {offenses} offense(s).")


bot = Bot()
bot.run()
