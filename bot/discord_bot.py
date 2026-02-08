# bot/discord_bot.py
import discord
import os
import aiohttp
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_BOT_TOKEN")
BACKEND_URL = os.getenv("BACKEND_URL")

# -----------------------------
# Validate environment variables
# -----------------------------
if not TOKEN:
    raise RuntimeError("❌ DISCORD_BOT_TOKEN is missing in .env")

if not BACKEND_URL:
    raise RuntimeError("❌ BACKEND_URL is missing in .env")

# -----------------------------
# Discord client setup
# -----------------------------
intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)

# -----------------------------
# Bot ready
# -----------------------------
@client.event
async def on_ready():
    print(f"✅ Logged in as {client.user}")
    await client.change_presence(activity=discord.Game(name="!ask <question>"))

# -----------------------------
# Message handler
# -----------------------------
@client.event
async def on_message(message):
    if message.author == client.user:
        return

    if message.content.startswith("!ask"):
        query = message.content.replace("!ask", "").strip()

        if not query:
            await message.channel.send(
                "❌ Please provide a question!\nExample: `!ask what is chunking?`"
            )
            return

        # Thinking message
        thinking_msg = await message.channel.send(
            "🔍 Searching knowledge base and generating answer..."
        )

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{BACKEND_URL}/api/rag-query",
                    json={"query": query},
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as resp:

                    if resp.status != 200:
                        raise Exception(f"Backend error: {resp.status}")

                    data = await resp.json()
                    answer = data.get("answer", "I received an empty response.")

            # Prevent Discord message length issues
            answer = answer[:1900]

            embed = discord.Embed(
                title="RAG Bot Answer",
                description=answer,
                color=discord.Color.blue()
            )
            embed.set_footer(text=f"Asked by {message.author.name}")

            sent_msg = await thinking_msg.edit(content=None, embed=embed)

            # Optional feedback reactions (good for evaluation)
            await sent_msg.add_reaction("👍")
            await sent_msg.add_reaction("👎")

        except aiohttp.ClientError as e:
            await thinking_msg.edit(
                content=f"❌ Error connecting to backend: {str(e)}"
            )
        except Exception as e:
            await thinking_msg.edit(
                content=f"❌ An unexpected error occurred: {str(e)}"
            )

# -----------------------------
# Run bot
# -----------------------------
def run_bot():
    client.run(TOKEN)

if __name__ == "__main__":
    run_bot()