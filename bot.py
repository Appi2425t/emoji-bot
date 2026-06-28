import os
import io
import discord
from discord.ext import commands
from PIL import Image

TOKEN = os.getenv("DISCORD_BOT_TOKEN")

if not TOKEN:
    raise SystemExit("DISCORD_BOT_TOKEN is not set. Add it in Railway → Settings → Variables.")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix=".", intents=intents)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

@bot.command(name="emoji")
async def emoji(ctx, size: int = 128):
    if not ctx.message.attachments:
        await ctx.send("Attach an image to convert to emoji.")
        return

    if size < 16 or size > 256:
        await ctx.send("Size must be between 16 and 256.")
        return

    attachment = ctx.message.attachments[0]

    if not any(attachment.filename.lower().endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".gif", ".webp"]):
        await ctx.send("Only PNG, JPG, GIF, and WEBP files are allowed.")
        return

    await ctx.send("Processing...")

    img_bytes = await attachment.read()
    img = Image.open(io.BytesIO(img_bytes))

    img = img.convert("RGBA")
    img = img.resize((size, size), Image.LANCZOS)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    file = discord.File(buf, filename="emoji.png")
    await ctx.send(file=file)

@bot.command(name="emoji8bit")
async def emoji8bit(ctx, size: int = 32):
    if not ctx.message.attachments:
        await ctx.send("Attach an image to convert to 8-bit emoji.")
        return

    if size < 8 or size > 128:
        await ctx.send("Size must be between 8 and 128.")
        return

    attachment = ctx.message.attachments[0]

    if not any(attachment.filename.lower().endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".gif", ".webp"]):
        await ctx.send("Only PNG, JPG, GIF, and WEBP files are allowed.")
        return

    await ctx.send("Processing...")

    img_bytes = await attachment.read()
    img = Image.open(io.BytesIO(img_bytes))

    img = img.convert("RGBA")
    img = img.resize((size, size), Image.NEAREST)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    file = discord.File(buf, filename="emoji_8bit.png")
    await ctx.send(file=file)

@bot.command(name="emojigif")
async def emojigif(ctx, size: int = 128, fps: int = 10):
    if not ctx.message.attachments:
        await ctx.send("Attach a GIF to convert to emoji.")
        return

    if size < 16 or size > 256:
        await ctx.send("Size must be between 16 and 256.")
        return

    attachment = ctx.message.attachments[0]

    if not attachment.filename.lower().endswith(".gif"):
        await ctx.send("Only GIF files are allowed for this command.")
        return

    await ctx.send("Processing...")

    img_bytes = await attachment.read()
    img = Image.open(io.BytesIO(img_bytes))

    frames = []
    try:
        while True:
            frame = img.copy().convert("RGBA")
            frame = frame.resize((size, size), Image.LANCZOS)
            frames.append(frame)
            img.seek(img.tell() + 1)
    except EOFError:
        pass

    if len(frames) == 1:
        await ctx.send("Only 1 frame found. Use `.emoji` for static images.")
        return

    buf = io.BytesIO()
    frames[0].save(
        buf,
        format="GIF",
        save_all=True,
        append_images=frames[1:],
        duration=1000 // fps,
        loop=0,
        transparency=0,
        disposal=2,
    )
    buf.seek(0)

    file = discord.File(buf, filename="emoji.gif")
    await ctx.send(file=file)

@bot.command(name="addemoji")
async def addemoji(ctx, name: str = "custom_emoji"):
    if not ctx.message.attachments:
        await ctx.send("Attach an image to add as a server emoji.")
        return

    if not ctx.guild:
        await ctx.send("This command can only be used in a server.")
        return

    if not ctx.author.guild_permissions.manage_emojis:
        await ctx.send("You need Manage Emojis permission.")
        return

    attachment = ctx.message.attachments[0]

    if not any(attachment.filename.lower().endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".gif", ".webp"]):
        await ctx.send("Only PNG, JPG, GIF, and WEBP files are allowed.")
        return

    img_bytes = await attachment.read()
    img = Image.open(io.BytesIO(img_bytes))

    img = img.convert("RGBA")
    img = img.resize((128, 128), Image.LANCZOS)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    file = discord.File(buf, filename="emoji.png")

    try:
        emoji = await ctx.guild.create_custom_emoji(name=name, image=img_bytes)
        await ctx.send(f"Added emoji: {emoji}")
    except discord.HTTPException as e:
        await ctx.send(f"Failed to add emoji: {e}")

bot.run(TOKEN)
