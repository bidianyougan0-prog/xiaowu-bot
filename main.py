import os, random, datetime, hashlib, json
import discord
from discord import app_commands
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

OWNER_ID = 1421280605450010710
HKT = datetime.timezone(datetime.timedelta(hours=8))
def today_hkt():
    return datetime.datetime.now(HKT).date()

# 積分/簽到/警告持久化：回歸前線（VM）後存喺本機 data.json，唔會因重啟清零。
# Railway 檔案系統係臨時嘅，重新部署仍會重置，所以長期運行要喺 VM 或掛 volume。
DATA_FILE = os.environ.get("BOT_DATA_FILE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json"))
def _load():
    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            d = json.load(f)
        return ({int(k): v for k, v in d.get("points", {}).items()},
                {int(k): v for k, v in d.get("signed", {}).items()},
                {int(k): v for k, v in d.get("strikes", {}).items()})
    except Exception:
        return {}, {}, {}
points, signed, strikes = _load()
def save_data():
    try:
        tmp = DATA_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"points": points, "signed": signed, "strikes": strikes}, f, ensure_ascii=False)
        os.replace(tmp, DATA_FILE)
    except Exception as e:
        print(f"save_data failed: {e}")

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Logged in as {bot.user}")

async def ai_chat(text, user_id=0):
    key=os.environ.get("OPENROUTER_API_KEY","")
    if not key:
        return "AI 聊天還未接駁，請武王先設定免費 API。"
    import urllib.request
    body=json.dumps({"model":"openrouter/free","messages":[{"role":"system","content":"你是小武，武王刷機小天才伺服器的助手，主人是武王。"+("現在說話的是主人武王，稱呼他武王。" if user_id in (OWNER_ID,1299742287248490548) else "現在說話的是伺服器成員。")+"用書面繁體中文，簡短友善，刷機問題提醒先備份、版本對應。問 img 下載時給官方入口：一加 https://service.oneplus.com/global/search/search-detail?id=2096327 小米 https://new.c.mi.com/global/miurom/index 華為 https://consumer.huawei.com/cn/support/ Pixel https://developers.google.com/android/images 並提醒型號地區完整版本對應，不給隨機 img。"},{"role":"user","content":text[:1000]}]}).encode()
    req=urllib.request.Request("https://openrouter.ai/api/v1/chat/completions",data=body,headers={"Content-Type":"application/json","Authorization":f"Bearer {key}"})
    import asyncio
    def call():
        with urllib.request.urlopen(req,timeout=30) as r:
            return json.load(r)["choices"][0]["message"]["content"]
    try:
        return (await asyncio.to_thread(call))[:1900]
    except Exception:
        return "AI 暫時忙碌，請稍後再試。"

@bot.tree.command(name="聊天", description="和小武自由聊天")
async def chat_cmd(interaction: discord.Interaction, 訊息: str):
    await interaction.response.defer()
    await interaction.followup.send(await ai_chat(訊息, interaction.user.id))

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
    seed = int(hashlib.md5((str(today_hkt())+str(interaction.user.id)).encode()).hexdigest(),16)
    stars = "★"*(seed%5+1)+"☆"*(4-seed%5)
    await interaction.response.send_message(f"🔮 今日刷機運勢 {stars}", ephemeral=True)

@bot.tree.command(name="簽到", description="每日簽到")
async def signin(interaction: discord.Interaction):
    today=str(today_hkt())
    if signed.get(interaction.user.id)==today:
        await interaction.response.send_message("❌ 今日已簽到，明天再來。", ephemeral=True); return
    signed[interaction.user.id]=today; points[interaction.user.id]=points.get(interaction.user.id,0)+10; save_data()
    await interaction.response.send_message(f"✅ 簽到成功，+10 分，現有 {points[interaction.user.id]} 分。", ephemeral=True)

@bot.tree.command(name="game", description="Chip Brawl 3D")
async def game(interaction: discord.Interaction):
    await interaction.response.send_message("🎮 https://weipei-offical.itch.io/chip-brawl-3d")

@bot.tree.command(name="chip", description="隨機抽芯片")
async def chip(interaction: discord.Interaction):
    await interaction.response.send_message("🔥 你抽中：" + random.choice(["驍龍 8 Elite","天璣 9400","展銳 T9100","馬鈴薯芯片","微波爐芯片","武芯·定鼎"]))


ONEPLUS={"8":"instantnoodle boot","8pro":"instantnoodlep boot","8t":"kebab boot","9":"lemonade boot","9pro":"lemonadep boot","9r":"lemonades boot","9rt":"martini boot","10pro":"negroni boot","10t":"ovaltine boot","11":"salami init_boot","12":"waffle init_boot","12r":"aston init_boot","13":"dodge init_boot","nord":"avicii boot","nord2":"denniz boot","nord3":"vitamin boot","nord4":"avalon init_boot","ace2":"udon boot","ace3":"astonc init_boot","pixel9":"tokay init_boot","pixel9a":"tegu init_boot"}
@bot.tree.command(name="一加img", description="一加/Pixel boot/init_boot 查詢")
@app_commands.describe(model="型號例如 8T、11、12、Nord3、Ace2、Pixel9")
async def oneplus_img(interaction: discord.Interaction, model: str):
    key=model.lower().replace(" ","").replace("oneplus","").replace("一加","")
    info=ONEPLUS.get(key)
    if info is None:
        await interaction.response.send_message("請輸入 8/8Pro/8T/9/9Pro/9R/9RT/10Pro/10T/11/12/12R/13/Nord/Nord2/Nord3/Nord4/Ace2/Ace3/Pixel9/Pixel9a", ephemeral=True); return
    src="https://developers.google.com/android/images" if key.startswith("pixel") else "https://www.oneplus.com/global/support/softwareupgrade"
    await interaction.response.send_message(f"📱 {model}：{info}.img，官方包 {src} 。型號、地區、完整版本必須對應，對不上不要刷，會變磚。教程打 /教程", ephemeral=True)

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
@bot.tree.command(name="github", description="GitHub 新專案")
async def github_cmd(interaction: discord.Interaction):
    await interaction.response.send_message("🐙 GitHub 熱門：https://github.com/trending", ephemeral=True)
@bot.tree.command(name="root", description="Root 工具")
async def root_cmd(interaction: discord.Interaction):
    await interaction.response.send_message("🎭 Magisk https://github.com/topjohnwu/Magisk/releases KernelSU https://github.com/tiann/KernelSU/releases", ephemeral=True)
TUTORIAL="""📖 找包提取修補教程
第一步，確認自己手機：設定→關於本機，記下型號、地區、完整系統版本。查代號和修補目標打 /一加img 型號。Pixel 9 tokay、9a tegu 修補 init_boot；一加11/12/12R/13/Nord4/Ace3 修補 init_boot；8到10T/Nord/Nord2/Nord3/Ace2 修補 boot。
第二步，找到自己的包：Pixel 去官方 Factory Images https://developers.google.com/android/images 下載對應代號版本底包。一加去官方支援 https://www.oneplus.com/global/support/softwareupgrade 找完整包，必須 full OTA，增量 OTA 不能提取。型號、地區、版本三樣完全對應，對不上不要刷，會變磚。改第三方 ROM 才走 LineageOS https://download.lineageos.org/ 或 GrapheneOS https://grapheneos.org/install/
第三步，提取 img：Pixel 底包解壓，裡面 image 開頭 zip 再解壓就有 init_boot.img 和 boot.img。一加完整包用 payload-dumper-go -p init_boot,boot -o extracted 完整包.zip 提取。保存原廠 img 做救磚備份，核對 hash。
第四步，Magisk 修補：把要修補的 img 傳到手機，Magisk→安裝→選擇並修補檔案，選該 img，生成 magisk_patched.img 傳回電腦。不要修補別人的 img，不要用別的版本。
第五步，刷入：解鎖 Bootloader 會清全部數據，先備份。進 fastboot，執行 fastboot flash init_boot magisk_patched.img（目標 boot 就 flash boot）。重啟開 Magisk 驗證。
第六步，救磚：開不了機回 fastboot 刷回原廠 img，還不行用官方完整包還原，不要亂刷其他版本。
求助請報型號、代號、地區、完整版本，只說機型名幫不到你。"""
@bot.tree.command(name="教程", description="找包提取修補教程")
async def tutorial(interaction: discord.Interaction):
    await interaction.response.send_message(TUTORIAL, ephemeral=True)
@bot.tree.command(name="los", description="LineageOS 查詢")
async def los_cmd(interaction: discord.Interaction):
    await interaction.response.send_message("🌿 LineageOS 官方：https://download.lineageos.org/ 支援名單 https://wiki.lineageos.org/devices/", ephemeral=True)
@bot.tree.command(name="幫助", description="指令表")
async def help_cmd(interaction: discord.Interaction):
    await interaction.response.send_message("🤖 指令：/刷機 /運勢 /簽到 /排行榜 /搶劫 /規則 /game /chip /一加img /apk /芯片對決 /芯片排行 /骰子 /github /root /教程 /los /幫助", ephemeral=True)


@bot.tree.command(name="規則", description="伺服器規則")
async def rules_cmd(interaction: discord.Interaction):
    await interaction.response.send_message("📜 伺服器規則\n1 禁止廣告/邀請連結\n2 禁止刷屏洗版\n3 禁止人身攻擊\n4 刷機前備份，版本對應\n5 禁止發佈惡意程式\n違規累計三次自動停權。", ephemeral=True)
@bot.tree.command(name="排行榜", description="積分排行榜")
async def leaderboard(interaction: discord.Interaction):
    top=sorted(points.items(),key=lambda x:-x[1])[:10]
    txt="🏆 積分排行榜\n" + ("\n".join(f"{i+1}. <@{uid}> {pts}分" for i,(uid,pts) in enumerate(top)) or "暫無資料，先 /簽到")
    await interaction.response.send_message(txt)
@bot.tree.command(name="刪除積分", description="刪除自己的積分資料")
async def delete_points(interaction: discord.Interaction):
    points.pop(interaction.user.id, None); save_data()
    await interaction.response.send_message("🗑️ 已刪除你的積分資料。", ephemeral=True)
@bot.tree.command(name="搶劫", description="搶劫其他玩家積分")
@app_commands.describe(target="目標玩家")
async def rob(interaction: discord.Interaction, target: discord.Member):
    if target.bot or target.id==interaction.user.id:
        await interaction.response.send_message("❌ 不能搶機器人或自己。", ephemeral=True); return
    if points.get(target.id,0)<20:
        await interaction.response.send_message("❌ 對方積分太少，不能搶。", ephemeral=True); return
    if random.random()<0.5:
        amt=min(random.randint(5,20), points[target.id]); points[target.id]-=amt; points[interaction.user.id]=points.get(interaction.user.id,0)+amt; save_data()
        await interaction.response.send_message(f"💰 搶劫成功！從 {target.mention} 搶到 {amt} 分。", ephemeral=True)
    else:
        points[interaction.user.id]=max(0,points.get(interaction.user.id,0)-10); save_data()
        await interaction.response.send_message("🚨 搶劫失敗，被罰 10 分。", ephemeral=True)


QUIZ=[("解鎖 Bootloader 會怎樣？",["清空資料，先備份","甚麼都不會","自動 root"],0),
("init_boot.img 必須怎樣？",["隨便找一個","型號地區版本完全對應","越新越好"],1),
("刷錯版本 img 會怎樣？",["手機變快","自動修復","變磚開不了機"],2)]
class QuizView(discord.ui.View):
    def __init__(self, uid, step=0):
        super().__init__(timeout=300); self.uid=uid; self.step=step
        q,opts,_=QUIZ[step]
        for i,o in enumerate(opts):
            b=discord.ui.Button(label=o, style=discord.ButtonStyle.primary)
            async def cb(inter, i=i):
                if inter.user.id!=self.uid:
                    await inter.response.send_message("這是別人的答題。", ephemeral=True); return
                if i!=QUIZ[self.step][2]:
                    await inter.response.edit_message(content="❌ 答錯了，再打 /答題 重試。先看公告置頂教程。", view=None); return
                if self.step<2:
                    await inter.response.edit_message(content=f"✅ 第{self.step+1}題正確。\n第{self.step+2}題：{QUIZ[self.step+1][0]}", view=QuizView(self.uid,self.step+1)); return
                role=discord.utils.get(inter.guild.roles, name="✅已驗證")
                if role is None:
                    role=await inter.guild.create_role(name="✅已驗證")
                await inter.user.add_roles(role)
                r2=discord.utils.get(inter.guild.roles, name="🌱新手上路")
                if r2: await inter.user.add_roles(r2)
                await inter.response.edit_message(content="🎉 三題全對，已驗證並獲得🌱新手上路，可以發言了！之後打 /進階答題 可升🔧資深刷機員。", view=None)
            b.callback=cb; self.add_item(b)
@bot.tree.command(name="刷機大冒險", description="特別活動：選對步驟過關領積分")
async def adventure_cmd(interaction: discord.Interaction):
    import random
    scenes=[("手機變磚開不了機，先做甚麼？","先備份和查型號版本"),("解鎖 Bootloader 前？","備份全部資料"),("init_boot 版本不對？","停手，找對應版本")]
    q,a=random.choice(scenes)
    await interaction.response.send_message(f"🎲 刷機大冒險\n情境：{q}\n正確做法：{a}\n記住：先備份，版本對應，不亂刷。", ephemeral=True)

@bot.tree.command(name="舉報", description="私下舉報其他成員，上報管理員")
async def report_cmd(interaction: discord.Interaction, 對象: str, 原因: str):
    ch = discord.utils.get(interaction.guild.text_channels, name="🚨舉報上報")
    msg = f"🚨 舉報上報\n舉報人：{interaction.user.mention} ({interaction.user.id})\n對象：{對象}\n原因：{原因}"
    if ch:
        await ch.send(msg)
        await interaction.response.send_message("✅ 已私下上報管理員，其他成員看不到。", ephemeral=True)
    else:
        owner = interaction.guild.owner
        if owner:
            await owner.send(msg)
        await interaction.response.send_message("✅ 已私下上報武王，其他成員看不到。", ephemeral=True)

ADV=[("增量 OTA 能直接提取完整 init_boot 嗎？",["能","不能，要完整包","隨便"],1),("修補 img 應該用誰的？",["別人的","自己同版本提取的","網上隨便找"],1),("Pixel 官方 Factory Image 應該怎樣分享？",["重新分發檔案","官方連結加教程","收費賣"],1)]
class AdvView(discord.ui.View):
    def __init__(self,uid,step=0):
        super().__init__(timeout=300);self.uid=uid;self.step=step
        for i,o in enumerate(ADV[step][1]):
            b=discord.ui.Button(label=o,style=discord.ButtonStyle.primary)
            async def cb(inter,i=i):
                if inter.user.id!=self.uid: await inter.response.send_message("這是別人的答題。",ephemeral=True);return
                if i!=ADV[self.step][2]: await inter.response.edit_message(content="❌ 答錯了，再打 /進階答題 重試。",view=None);return
                if self.step<2: await inter.response.edit_message(content=f"✅ 正確。第{self.step+2}題：{ADV[self.step+1][0]}",view=AdvView(self.uid,self.step+1));return
                r=discord.utils.get(inter.guild.roles,name="🔧資深刷機員")
                if r: await inter.user.add_roles(r)
                await inter.response.edit_message(content="🎉 進階答題通過，獲得🔧資深刷機員！幫助別人可由管理員授予🤝熱心幫助。",view=None)
            b.callback=cb;self.add_item(b)
@bot.tree.command(name="進階答題", description="通過獲得資深刷機員身份組")
async def adv_cmd(interaction: discord.Interaction):
    await interaction.response.send_message(f"📝 進階答題第1題：{ADV[0][0]}",view=AdvView(interaction.user.id),ephemeral=True)

@bot.tree.command(name="活動", description="查看本週活動")
async def event_cmd(interaction: discord.Interaction):
    await interaction.response.send_message("🎉 本週活動\n1. 刷機大冒險：/刷機大冒險 過關\n2. 進階答題：/進階答題 升資深刷機員\n3. 每日簽到：/簽到 領積分，/排行榜 爭前十\n4. 手機分享：分享桌面設定，熱心幫助別人可獲🤝熱心幫助", ephemeral=True)

@bot.tree.command(name="答題", description="入群刷機答題，通過才可發言")
async def quiz_cmd(interaction: discord.Interaction):
    await interaction.response.send_message(f"📝 入群答題第1題：{QUIZ[0][0]}", view=QuizView(interaction.user.id), ephemeral=True)

@bot.event
async def on_member_join(member):
    channel = None
    for ch in member.guild.text_channels:
        if "聊天一" in ch.name or "歡迎" in ch.name:
            channel = ch; break
    if channel is None and member.guild.system_channel:
        channel = member.guild.system_channel
    if channel is None: return
    try:
        await channel.send(f"👋 歡迎 {member.mention} 加入「武王刷機小天才」！\n先看公告頻道的置頂教程，打 /教程 看找包提取修補全流程，/一加img 查型號代號，/刷機 選品牌，/答題 通過三條刷機題才可發言，/簽到 每日領積分。\n求助請報型號＋代號＋地區＋完整版本。⛔ 不要在「禁止發言-自動停權」頻道發言，會被自動停權。祝刷機順利，先備份！")
    except Exception as e:
        print(f"Welcome failed: {e}")

@bot.event
async def on_message(message):
    if message.author.bot or message.author.id==OWNER_ID: return
    # 蜜罐頻道：在「禁止發言-自動停權」頻道發言自動停權（擁有者/機器人已豁免）
    if "禁止發言-自動停權" in getattr(message.channel, "name", ""):
        try: await message.delete()
        except Exception: pass
        try:
            await message.author.ban(reason="蜜罐頻道發言自動停權", delete_message_seconds=3600)
            print(f"Honeypot ban: {message.author} ({message.author.id}) in {message.channel}")
        except Exception as e:
            print(f"Honeypot ban failed for {message.author.id}: {e}")
        return
    if any(k in message.content for k in ["discord.gg/","免費領","加微信"]):
        try: await message.delete()
        except Exception: pass
        strikes[message.author.id]=strikes.get(message.author.id,0)+1; save_data()
        await message.channel.send(f"⚠️ {message.author.mention} 廣告已刪除，警告 {strikes[message.author.id]}/3。")
        if strikes[message.author.id]>=3:
            try: await message.author.ban(reason="廣告三次")
            except Exception: pass
        return
    await bot.process_commands(message)

bot.run(os.environ["DISCORD_BOT_TOKEN"])
