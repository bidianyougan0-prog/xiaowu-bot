import os, random, datetime, hashlib
import discord
from discord import app_commands
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Logged in as {bot.user}")

@bot.tree.command(name="刷機", description="刷機小天才選單")
async def flash(interaction: discord.Interaction):
    view = discord.ui.View()
    for label, brand in [("小米","小米"),("紅米","紅米"),("一加","一加"),("三星","三星"),("Pixel","Pixel")]:
        btn = discord.ui.Button(label=label, style=discord.ButtonStyle.primary)
        async def cb(inter, b=brand):
            await inter.response.send_message(f"📱 {b} 刷機資料：輸入型號查詢，官方來源見頻道公告。", ephemeral=True)
        btn.callback = cb
        view.add_item(btn)
    await interaction.response.send_message("🔧 刷機小天才：選擇品牌", view=view, ephemeral=True)

@bot.tree.command(name="運勢", description="今日刷機運勢")
async def fortune(interaction: discord.Interaction):
    seed = int(hashlib.md5((str(datetime.date.today())+str(interaction.user.id)).encode()).hexdigest(),16)
    stars = "★"*(seed%5+1)+"☆"*(4-seed%5)
    await interaction.response.send_message(f"🔮 今日刷機運勢 {stars}", ephemeral=True)

@bot.tree.command(name="簽到", description="每日簽到")
async def signin(interaction: discord.Interaction):
    await interaction.response.send_message("✅ 簽到成功，+10 分。", ephemeral=True)

@bot.tree.command(name="game", description="Chip Brawl 3D")
async def game(interaction: discord.Interaction):
    await interaction.response.send_message("🎮 https://weipei-offical.itch.io/chip-brawl-3d")

@bot.tree.command(name="chip", description="隨機抽芯片")
async def chip(interaction: discord.Interaction):
    await interaction.response.send_message("🔥 你抽中：" + random.choice(["驍龍 8 Elite","天璣 9400","展銳 T9100","馬鈴薯芯片","微波爐芯片","武芯·定鼎"]))

bot.run(os.environ["DISCORD_BOT_TOKEN"])
