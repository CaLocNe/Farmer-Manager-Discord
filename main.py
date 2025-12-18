import discord
from discord.ext import commands, tasks
import asyncio, json, re
from datetime import datetime, timedelta
import os

TOKEN = os.getenv("MTQ1MDg4ODY0NDQ3Nzk4MDgzNA.GM2Q6e.qRTOyCwO1w1PFb9VzSbX7akassS2BWTEYjuIYI")
DATA_FILE = "data.json"

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return []

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def parse_input(text):
    match = re.match(r"(.+?)_(.+?)_(\d+)H(\d+)P", text)
    if not match:
        return None
    return match.groups()

@bot.tree.command(name="add", description="Thêm tài khoản farm")
async def add(interaction: discord.Interaction):
    await interaction.response.send_message(
        "📌 Nhập theo mẫu:\n`Tên_TàiNguyên_2H30P`",
        ephemeral=True
    )

    def check(msg):
        return msg.author == interaction.user and msg.channel == interaction.channel

    msg = await bot.wait_for("message", check=check)
    parsed = parse_input(msg.content)

    if not parsed:
        await interaction.followup.send("❌ Sai định dạng!", ephemeral=True)
        return

    name, resource, h, m = parsed
    h, m = int(h), int(m)
    end_time = datetime.utcnow() + timedelta(hours=h, minutes=m)

    data = load_data()
    data.append({
        "user": interaction.user.id,
        "channel": interaction.channel.id,
        "name": name,
        "resource": resource,
        "time": end_time.timestamp()
    })
    save_data(data)

    await interaction.followup.send(
        f"✅ **Đã Thêm Tài Khoản**\n"
        f"• Tên: `{name}`\n"
        f"• Tài nguyên: `{resource}`\n"
        f"• Thời gian: `{h}H{m}P`"
    )

@tasks.loop(seconds=30)
async def check_time():
    now = datetime.utcnow().timestamp()
    data = load_data()
    remain = []

    for item in data:
        if now >= item["time"]:
            channel = bot.get_channel(item["channel"])
            if channel:
                await channel.send(
                    f"⏰ **ĐẾN GIỜ FARM!**\n"
                    f"Tài khoản: `{item['name']}`\n"
                    f"Tài nguyên: `{item['resource']}`"
                )
        else:
            remain.append(item)

    save_data(remain)

@bot.event
async def on_ready():
    await bot.tree.sync()
    check_time.start()
    print("Bot đã online")

bot.run(TOKEN)
