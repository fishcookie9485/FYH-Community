import discord
import re

TOKEN = "MTQwNjI1MjYyNTI2MjgwOTA5OA.GWXwhT.iXxtEJWY89I5kYUwzUxyU8SKiDN8ZE9y84f_Cc"
SOURCE_CHANNEL_ID = 1405446907035254798  # first channel where you get your hits
TARGET_CHANNEL_ID = 1406182578506956810  # second channel
PREFIX = "."  # Command prefix

intents = discord.Intents.default()
intents.message_content = True

bot = discord.Client(intents=intents)

def clean_embed(embed: discord.Embed) -> discord.Embed:
    # Add BlueFire emojis to title (using actual emoji if possible)
    original_title = embed.title or "Live Hits"
    blue_fire_emoji = "<:BlueFire:1406251660661227571>"  # Replace with actual BlueFire emoji ID
    new_title = f"{blue_fire_emoji} {original_title} {blue_fire_emoji}"
    
    new_embed = discord.Embed(
        title=new_title,
        color=embed.color or discord.Color.blue()
    )

    # Preserve thumbnail (Roblox profile picture)
    if embed.thumbnail:
        new_embed.set_thumbnail(url=embed.thumbnail.url)
    
    # Preserve image if it exists
    if embed.image:
        new_embed.set_image(url=embed.image.url)

    emoji_pattern = re.compile(r":[^:]+:|<a?:\w+:\d+>")
    description = embed.description or ""

    # Add Robux emoji next to Robux mentions
    robux_emoji = "<:robux:1405452141535170622>"
    description = description.replace("Robux", f"Robux {robux_emoji}")
    description = description.replace("robux", f"robux {robux_emoji}")

    # Remove specific unwanted parts
    description_lines = description.split("\n")
    cleaned_lines = []
    skip_next = False
    for line in description_lines:
        stripped = line.strip()

        if skip_next:  # Skip password line
            skip_next = False
            continue

        if stripped.lower().startswith("password"):
            skip_next = True
            continue
        if "account age" in stripped.lower():
            continue
        if "victimflag" in stripped.lower() or "ipinfo.io" in stripped.lower():
            continue
        if "collectiblesfalse" in stripped.lower():
            continue
        if "+1 HIT • You've Earned 1 FYH Community XP" in stripped:
            continue
        if stripped.startswith("## [**__Check Cookie__**]") or stripped.startswith("[**__Discord Server__**]"):
            continue

        cleaned_lines.append(line)

    description = "\n".join(cleaned_lines)
    description = emoji_pattern.sub("", description).strip()
    new_embed.description = description

    # Clean fields and add collection emojis
    for field in embed.fields:
        name_clean = emoji_pattern.sub("", field.name)
        value_clean = emoji_pattern.sub("", field.value)

        if "password" in name_clean.lower():
            continue
        if "account age" in name_clean.lower():
            continue
        if "victimflag" in name_clean.lower():
            continue
            
        # Add collection emojis
        if "collectibles" in name_clean.lower():
            values = [v.strip() for v in value_clean.split("\n") if v.strip()]
            new_values = []
            emojis = [
                "<:HeadlessHorseman:1406248100099653642>",
                "<:korblox:1406248202293870742>",
                "<:verifiedhat:1406248282430111855>"
            ]
            for i, val in enumerate(values[:3]):  # Only process first 3 lines
                new_values.append(f"{emojis[i]} {val}")
            if len(values) > 3:  # Keep any additional lines
                new_values.extend(values[3:])
            value_clean = "\n".join(new_values)

        new_embed.add_field(name=name_clean, value=value_clean, inline=field.inline)

    # Footer and author clean
    if embed.footer and embed.footer.text:
        new_embed.set_footer(text=emoji_pattern.sub("", embed.footer.text))
    if embed.author and embed.author.name:
        new_embed.set_author(name=emoji_pattern.sub("", embed.author.name))

    return new_embed

@bot.event
async def on_message(message):
    # Auto-copy embeds from source channel
    if message.channel.id == SOURCE_CHANNEL_ID and message.embeds:
        embed = message.embeds[0]
        cleaned = clean_embed(embed)
        target_channel = bot.get_channel(TARGET_CHANNEL_ID)
        if target_channel:
            await target_channel.send(embed=cleaned)

    # .test command
    if message.content.strip().lower() == f"{PREFIX}test":
        source_channel = bot.get_channel(SOURCE_CHANNEL_ID)
        if not source_channel:
            await message.channel.send("Source channel not found.")
            return

        async for msg in source_channel.history(limit=50):
            if msg.embeds:
                embed = msg.embeds[0]
                cleaned = clean_embed(embed)
                target_channel = bot.get_channel(TARGET_CHANNEL_ID)
                if target_channel:
                    await target_channel.send(embed=cleaned)
                    await message.channel.send("✅ Sent latest embed.")
                return

        await message.channel.send("No embeds found in recent messages.")

bot.run(TOKEN)