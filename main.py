import discord
from discord import app_commands
from discord.ext import tasks
import asyncio
import os
from datetime import datetime, timedelta

TOKEN = os.getenv("TOKEN")

intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)

data = []  # lưu tạm RAM

@client.event
async def on_ready():
    await tree.sync()
    print(f"✅ Bot online: {client.user}")

@tree.command(name="add", description="Thêm tài khoản farm")
async def add(
    interaction: discord.Interaction,
    info: str
):
    """
    Ví dụ:
    AutoFarm001_Food_2H30P
    """
    try:
        name, resource, time_raw = info.split("_")

        hours = int(time_raw.split("H")[0])
        minutes = int(time_raw.split("H")[1].replace("P", ""))

        notify_time = datetime.utcnow() + timedelta(hours=hours, minutes=minutes)

        data.append({
            "user": interaction.user.id,
            "name": name,
            "resource": resource,
            "time": notify_time
        })

        await interaction.response.send_message(
            f"✅ **Đã thêm tài khoản**\n"
            f"👤 Tên: `{name}`\n"
            f"📦 Tài nguyên: `{resource}`\n"
            f"⏰ Thời gian: `{hours}H{minutes}P`",
            ephemeral=True
        )

    except Exception:
        await interaction.response.send_message(
            "❌ Sai định dạng\nVí dụ: `AutoFarm001_Food_2H30P`",
            ephemeral=True
        )

@tasks.loop(seconds=30)
async def check_time():
    now = datetime.utcnow()
    for item in data[:]:
        if now >= item["time"]:
            user = await client.fetch_user(item["user"])
            await user.send(
                f"⏰ **ĐẾN GIỜ FARM**\n"
                f"Tài khoản: `{item['name']}`\n"
                f"Tài nguyên: `{item['resource']}`"
            )
            data.remove(item)

@check_time.before_loop
async def before():
    await client.wait_until_ready()

check_time.start()
client.run(TOKEN)
