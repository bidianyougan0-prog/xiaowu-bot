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
    today=str(datetime.date.today())
    if signed.get(interaction.user.id)==today:
        await interaction.response.send_message("❌ 今日已簽到，明天再來。", ephemeral=True); return
    signed[interaction.user.id]=today; points[interaction.user.id]=points.get(interaction.user.id,0)+10
    await interaction.response.send_message(f"✅ 簽到成功，+10 分，現有 {points[interaction.user.id]} 分。", ephemeral=True)

@bot.tree.command(name="game", description="Chip Brawl 3D")
async def game(interaction: discord.Interaction):
    await interaction.response.send_message("🎮 https://weipei-offical.itch.io/chip-brawl-3d")

@bot.tree.command(name="chip", description="隨機抽芯片")
async def chip(interaction: discord.Interaction):
    await interaction.response.send_message("🔥 你抽中：" + random.choice(["驍龍 8 Elite","天璣 9400","展銳 T9100","馬鈴薯芯片","微波爐芯片","武芯·定鼎"]))


ONEPLUS={"8":"instantnoodle boot","8t":"kebab boot","9":"lemonade boot","10pro":"negroni boot","11":"salami init_boot","12":"waffle init_boot","13":"dodge init_boot"}
@bot.tree.command(name="一加img", description="一加 boot/init_boot 查詢")
@app_commands.describe(model="型號例如 8T、11、12")
async def oneplus_img(interaction: discord.Interaction, model: str):
    key=model.lower().replace(" ","").replace("oneplus","").replace("一加","")
    info=ONEPLUS.get(key,"請輸入 8/8T/9/10Pro/11/12/13")
    await interaction.response.send_message(f"📱 一加 {model}：{info}.img，官方包 https://www.oneplus.com/global/support/softwareupgrade 提取 payload.bin 後修補。版本必須對應。", ephemeral=True)

@bot.tree.command(name="apk", description="推薦 APK 官方下載")
async def apk_cmd(interaction: discord.Interaction):
    await interaction.response.send_message("📦 推薦 APK（官方下載）\n• Magisk 約12MB https://github.com/topjohnwu/Magisk/releases\n• KernelSU 約15MB https://github.com/tiann/KernelSU/releases\n• APatch https://github.com/bmax121/APatch/releases\n• LSPosed 約3MB https://github.com/LSPosed/LSPosed/releases\n安裝包之後會上傳到 root 頻道。", ephemeral=True)


CHIPS=["驍龍 8 Elite","驍龍 888","驍龍 865","驍龍 810","天璣 9400","天璣 9300","展銳 T9100","蘋果 A18 Pro","麒麟 9000","馬鈴薯芯片","微波爐芯片","武芯·定鼎"]
@bot.tree.command(name="芯片對決", description="隨機兩芯片對決")
async def chip_battle(interaction: discord.Interaction):
    a,b=random.sample(CHIPS,2)
    await interaction.response.send_message(f"⚔️ {a} VS {b}，勝者：{random.choice([a,b])}！")
@bot.tree.command(name="芯片排行", description="芯片排行榜")
async def chip_rank(interaction: discord.Interaction):
    await interaction.response.send_message("🏆 芯片排行：1 驍龍 8 Elite 2 天璣 9400 3 蘋果 A18 Pro 4 武芯·定鼎 5 馬鈴薯芯片", ephemeral=True)
@bot.tree.command(name="骰子", description="擲骰子")
async def dice(interaction: discord.Interaction):
    await interaction.response.send_message(f"🎲 {random.randint(1,6)}")
@bot.tree.command(name="新聞", description="香港新聞")
async def news(interaction: discord.Interaction):
    await interaction.response.send_message("📰 香港電台新聞：https://news.rthk.hk/rthk/ch/", ephemeral=True)
@bot.tree.command(name="github", description="GitHub 新專案")
async def github_cmd(interaction: discord.Interaction):
    await interaction.response.send_message("🐙 GitHub 熱門：https://github.com/trending", ephemeral=True)
@bot.tree.command(name="root", description="Root 工具")
async def root_cmd(interaction: discord.Interaction):
    await interaction.response.send_message("🎭 Magisk https://github.com/topjohnwu/Magisk/releases KernelSU https://github.com/tiann/KernelSU/releases", ephemeral=True)
@bot.tree.command(name="教程", description="刷機教程")
async def tutorial(interaction: discord.Interaction):
    await interaction.response.send_message("📖 1備份 2解鎖Bootloader 3下載對應ROM提取boot/init_boot 4Magisk修補 5fastboot刷入", ephemeral=True)
@bot.tree.command(name="los", description="LineageOS 查詢")
async def los_cmd(interaction: discord.Interaction):
    await interaction.response.send_message("🌿 LineageOS 官方：https://download.lineageos.org/ 支援名單 https://wiki.lineageos.org/devices/", ephemeral=True)
@bot.tree.command(name="幫助", description="指令表")
async def help_cmd(interaction: discord.Interaction):
    await interaction.response.send_message("🤖 指令：/刷機 /運勢 /簽到 /game /chip /一加img /apk /芯片對決 /芯片排行 /骰子 /新聞 /github /root /教程 /los", ephemeral=True)


@bot.tree.command(name="規則", description="伺服器規則")
async def rules_cmd(interaction: discord.Interaction):
    await interaction.response.send_message("📜 伺服器規則\n1 禁止廣告/邀請連結\n2 禁止刷屏洗版\n3 禁止人身攻擊\n4 刷機前備份，版本對應\n5 禁止發佈惡意程式\n違規累計三次自動停權。", ephemeral=True)
strikes={}

points={}; signed={}
@bot.tree.command(name="排行榜", description="積分排行榜")
async def leaderboard(interaction: discord.Interaction):
    top=sorted(points.items(),key=lambda x:-x[1])[:10]
    txt="🏆 積分排行榜\n" + ("\n".join(f"{i+1}. <@{uid}> {pts}分" for i,(uid,pts) in enumerate(top)) or "暫無資料，先 /簽到")
    await interaction.response.send_message(txt)
@bot.tree.command(name="搶劫", description="搶劫其他玩家積分")
@app_commands.describe(target="目標玩家")
async def rob(interaction: discord.Interaction, target: discord.Member):
    if target.bot or target.id==interaction.user.id:
        await interaction.response.send_message("❌ 不能搶機器人或自己。", ephemeral=True); return
    if points.get(target.id,0)<20:
        await interaction.response.send_message("❌ 對方積分太少，不能搶。", ephemeral=True); return
    if random.random()<0.5:
        amt=random.randint(5,20); points[target.id]-=amt; points[interaction.user.id]=points.get(interaction.user.id,0)+amt
        await interaction.response.send_message(f"💰 搶劫成功！從 {target.mention} 搶到 {amt} 分。")
    else:
        points[interaction.user.id]=max(0,points.get(interaction.user.id,0)-10)
        await interaction.response.send_message("🚨 搶劫失敗，被罰 10 分。")

@bot.event
async def on_message(message):
    if message.author.bot: return
    if any(k in message.content for k in ["discord.gg/","免費領","加微信"]):
        try: await message.delete()
        except Exception: pass
        strikes[message.author.id]=strikes.get(message.author.id,0)+1
        await message.channel.send(f"⚠️ {message.author.mention} 廣告已刪除，警告 {strikes[message.author.id]}/3。")
        if strikes[message.author.id]>=3:
            try: await message.author.ban(reason="廣告三次")
            except Exception: pass
        return
    await bot.process_commands(message)

bot.run(os.environ["DISCORD_BOT_TOKEN"])
