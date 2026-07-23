import discord
from discord.ext import commands
from google import genai
import random
from datetime import date

# --- API VE CLIENT AYARLARI ---
DISCORD_TOKEN = "MTUyOTc3NTMxNDEzNjIwNzM3Mg.Gnt7nM.tDJoWeSu8ZKrcE0gWQzqfPdxXNigcbalb4iewE"
GEMINI_API_KEY = "AQ.Ab8RN6LmF92Fygy0NWTlk3FMej0dlG6odrmZC_CZTi3FTq5hdg"

ai_client = genai.Client(api_key="AQ.Ab8RN6LmF92Fygy0NWTlk3FMej0dlG6odrmZC_CZTi3FTq5hdg")

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# Veri depolama alanları
cuzdanlar = {}           
gunluk_para_basma = {}   
enflasyon_orani = 0.0    

@bot.event
async def on_ready():
    print(f"KazeBot başarıyla giriş yaptı: {bot.user.name}")

# --- !yardım Komutu (aliases kısmı kaldırıldı) ---
@bot.command(name="yardım")
async def yardim(ctx):
    embed = discord.Embed(
        title="🤖 KazeBot Komut Listesi",
        description="Sunucu içi ekonomi ve AI komutları:",
        color=discord.Color.blue()
    )
    embed.add_field(name="`!ai <mesaj>`", value="Yapay zeka ile sohbet eder.", inline=False)
    embed.add_field(name="`!bakiye`", value="Cüzdanındaki paranı gösterir.", inline=False)
    embed.add_field(name="`!calis`", value="Çalışarak rastgele para kazanırsın.", inline=False)
    embed.add_field(name="`!paratransfer <@kullanıcı> <miktar>`", value="Etiketlenen kişiye para gönderir.", inline=False)
    embed.add_field(name="`!parabasma <miktar>`", value="[Yönetici/Mod] Kişi başına günlük max 70.000 para basar.", inline=False)
    embed.add_field(name="`!toplumaaş`", value="[Yönetici] Sunucudaki herkese 680 TL dağıtır.", inline=False)
    embed.add_field(name="`!topluikramiye`", value="[Yönetici] Sunucudaki herkese 1000 TL ikramiye verir.", inline=False)
    embed.add_field(name="`!enflasyon`", value="Güncel enflasyon oranını gösterir.", inline=False)
    
    await ctx.send(embed=embed)

# --- !ai Komutu (Yapay Zeka Sohbeti) ---
@bot.command(name="ai")
async def ai_sohbet(ctx, *, mesaj: str = None):
    if not mesaj:
        await ctx.send("Lütfen yapay zekaya bir şeyler yaz! Örnek: `!ai Selam`")
        return

    async with ctx.typing():
        try:
            response = ai_client.models.generate_content(
                model="gemini-2.0-flash",
                contents=mesaj
            )
            if response and response.text:
                await ctx.send(response.text)
        except Exception as e:
            print(f"Hata detayı: {e}")
            await ctx.send("Beynimde geçici bir hata oluştu, lütfen biraz sonra tekrar dene.")

# --- BAKIYE & ÇALIŞMA ---
@bot.command(name="bakiye", aliases=["para", "wallet"])
async def bakiye_gor(ctx):
    kullanici_id = ctx.author.id
    bakiye = cuzdanlar.get(kullanici_id, 0)
    await ctx.send(f"💰 **{ctx.author.name}**, cüzdanında **{bakiye:,.2f} TL** var!")

@bot.command(name="calis", aliases=["work"])
async def calis(ctx):
    kullanici_id = ctx.author.id
    kazanc = random.randint(50, 200)
    cuzdanlar[kullanici_id] = cuzdanlar.get(kullanici_id, 0) + kazanc
    await ctx.send(f"💼 Çalıştın ve **{kazanc} TL** kazandın! Toplam bakiye: **{cuzdanlar[kullanici_id]:,.2f} TL**.")

# --- !paratransfer Komutu ---
@bot.command(name="paratransfer", aliases=["gönder", "transfer"])
async def paratransfer(ctx, hedef: discord.Member = None, miktar: float = 0):
    if not hedef or miktar <= 0:
        await ctx.send("❌ Kullanım: `!paratransfer @kullanıcı miktar` (Örn: `!paratransfer @Ali 500`)")
        return

    gonderen_id = ctx.author.id
    hedef_id = hedef.id

    if gonderen_id == hedef_id:
        await ctx.send("❌ Kendine para gönderemezsin!")
        return

    gonderen_bakiye = cuzdanlar.get(gonderen_id, 0)

    if gonderen_bakiye < miktar:
        await ctx.send(f"❌ Yetersiz bakiye! Cüzdanında **{gonderen_bakiye:,.2f} TL** var.")
        return

    cuzdanlar[gonderen_id] = gonderen_bakiye - miktar
    cuzdanlar[hedef_id] = cuzdanlar.get(hedef_id, 0) + miktar

    await ctx.send(f"✅ Başarıyla **{hedef.name}** adlı kullanıcıya **{miktar:,.2f} TL** gönderildi!")

# --- !parabasma Komutu ---
@bot.command(name="parabasma")
@commands.has_permissions(administrator=True, manage_messages=True)
async def parabasma(ctx, miktar: float = 0):
    if miktar <= 0:
        await ctx.send("❌ Lütfen basılacak geçerli bir miktar girin. Örn: `!parabasma 10000`")
        return

    bugun = date.today()
    kullanici_id = ctx.author.id
    anahtar = (kullanici_id, bugun)

    bugun_basilan = gunluk_para_basma.get(anahtar, 0)
    kalan_limit = 70000 - bugun_basilan

    if miktar > kalan_limit:
        await ctx.send(f"❌ Günlük para basma limitini aştın! Bugün en fazla **{kalan_limit:,.2f} TL** daha basabilirsin (Günlük limit: 70.000 TL).")
        return

    gunluk_para_basma[anahtar] = bugun_basilan + miktar
    cuzdanlar[kullanici_id] = cuzdanlar.get(kullanici_id, 0) + miktar

    global enflasyon_orani
    enflasyon_orani += (miktar / 100000) * 1.5

    await ctx.send(f"🖨️ Matbaa çalıştı! **{miktar:,.2f} TL** basıldı ve cüzdanına eklendi. Güncel enflasyon: **%{enflasyon_orani:.2f}**")

@parabasma.error
async def parabasma_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ Bu komutu yalnızca **Yöneticiler veya Moderatörler** kullanabilir!")

# --- !toplumaaş Komutu ---
@bot.command(name="toplumaaş")
@commands.has_permissions(administrator=True)
async def toplumaas(ctx):
    dagitilacak = 680
    sayac = 0
    for uye in ctx.guild.members:
        if not uye.bot:
            cuzdanlar[uye.id] = cuzdanlar.get(uye.id, 0) + dagitilacak
            sayac += 1

    global enflasyon_orani
    enflasyon_orani += 2.5

    await ctx.send(f"💸 Topluma aş/maaş dağıtıldı! Sunucudaki **{sayac}** kişiye kişi başı **{dagitilacak} TL** verildi.")

@toplumaas.error
async def toplumaas_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ Bu komutu yalnızca **Yöneticiler** kullanabilir!")

# --- !topluikramiye Komutu ---
@bot.command(name="topluikramiye")
@commands.has_permissions(administrator=True)
async def topluikramiye(ctx):
    dagitilacak = 1000
    sayac = 0
    for uye in ctx.guild.members:
        if not uye.bot:
            cuzdanlar[uye.id] = cuzdanlar.get(uye.id, 0) + dagitilacak
            sayac += 1

    global enflasyon_orani
    enflasyon_orani += 4.0

    await ctx.send(f"🎉 Toplu ikramiye dağıtıldı! Sunucudaki **{sayac}** kişiye kişi başı **{dagitilacak} TL** ikramiye yatırıldı!")

@topluikramiye.error
async def topluikramiye_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ Bu komutu yalnızca **Yöneticiler** kullanabilir!")

# --- !enflasyon Komutu ---
@bot.command(name="enflasyon")
async def enflasyon(ctx):
    await ctx.send(f"📈 Güncel Piyasa Enflasyon Oranı: **%{enflasyon_orani:.2f}**")

bot.run("MTUyOTc3NTMxNDEzNjIwNzM3Mg.Gnt7nM.tDJoWeSu8ZKrcE0gWQzqfPdxXNigcbalb4iewE")