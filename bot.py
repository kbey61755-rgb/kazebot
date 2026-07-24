from dotenv import load_dotenv
load_dotenv()

import discord
from discord.ext import commands
import os
from google import genai
import random
from datetime import date, datetime, timedelta
from flask import Flask
from threading import Thread

# --- RENDER 7/24 AKTİFLİK İÇİN WEB SUNUCUSU ---
app = Flask('')

@app.route('/')
def home():
    return "🚀 KazeBot aktif ve çalışıyor!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- API VE CLIENT AYARLARI ---
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

ai_client = genai.Client(api_key=GEMINI_API_KEY)

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# --- VERİ DEPOLAMA ALANLARI ---
cuzdanlar = {}           
dolar_cuzdanlari = {}    
euro_cuzdanlari = {}     
altinlar = {}            

gunluk_para_basma = {}   
gunluk_odeme_zamanlari = {} 
aylik_odeme_zamanlari = {}   
enflasyon_orani = 1.2    
temel_faiz_orani = 5.0   
krediler = {}            

DOLAR_KUR = 48.5
EURO_KUR = 55.0
GRAM_ALTIN_FIYAT = 6300.0
CEYREK_ALTIN_FIYAT = 11450.0
YARIM_ALTIN_FIYAT = 20500.0
TAM_ALTIN_FIYAT = 56000.0

@bot.event
async def on_ready():
    print(f"🤖 KazeBot başarıyla giriş yaptı: {bot.user.name}")

# --- !yardım Komutu ---
@bot.command(name="yardım")
async def yardim(ctx):
    embed = discord.Embed(
        title="🌟 KazeBot Ekonomi, Yatırım & Moderasyon Komutları 🌟",
        description="Sunucu içi gelişmiş finans, yatırım ve yönetim komutları:",
        color=discord.Color.from_rgb(88, 101, 242)
    )
    embed.add_field(name="💬 `!ai <mesaj>`", value="Yapay zeka ile sohbet eder.", inline=False)
    embed.add_field(name="📜 `!yardım`", value="Tüm komutları ve işlevlerini gösterir.", inline=False)
    embed.add_field(name="💼 `!bakiye`", value="Cüzdanındaki TL, Dolar, Euro ve altınlarını gösterir.", inline=False)
    embed.add_field(name="🏦 `!sunucukasası`", value="Sunucudaki toplam TL, döviz ve altın rezervlerini gösterir.", inline=False)
    embed.add_field(name="🖨️ `!parabasma <miktar>`", value="*(Mod/Yönetici)* Günlük 1.000.000 TL limitli para basar.", inline=False)
    embed.add_field(name="💳 `!kredi <miktar>`", value="100.000 TL'ye kadar 4 gün vadeli faizli kredi çeker.", inline=False)
    embed.add_field(name="📊 `!faiz`", value="Güncel faiz, enflasyon ve kur oranlarını gösterir.", inline=False)
    embed.add_field(name="🎲 `!çalış <miktar>`", value="%50 şansla paranı katlar veya kaybedersin.", inline=False)
    embed.add_field(name="☀️ `!günlükyevmiye`", value="Günlük 500 TL yevmiye paranı alırsın.", inline=False)
    embed.add_field(name="💰 `!aylıkpara`", value="Aylık 15.000 TL maaşını alırsın.", inline=False)
    embed.add_field(name="💵 `!dolarçevir <%oran>`", value="TL paranı belirttiğin yüzde oranında Dolara çevirir.", inline=False)
    embed.add_field(name="💶 `!euroçevir <%oran>`", value="TL paranı belirttiğin yüzde oranında Euroya çevirir.", inline=False)
    embed.add_field(name="💵 `!dolarbozdur <miktar>`", value="Sahip olduğun doları TL'ye çevirir.", inline=False)
    embed.add_field(name="💶 `!eurobozdur <miktar>`", value="Sahip olduğun euroyu TL'ye çevirir.", inline=False)
    embed.add_field(name="🪙 `!gramal` | `!çeyrekal` | `!yarımal` | `!tamal`", value="Bütçene göre altın yatırımı yaparsın.", inline=False)
    embed.add_field(name="🛡️ `!yetkisıralama`", value="Sunucudaki yetkileri en yüksekten en düşüğe sıralar.", inline=False)
    embed.add_field(name="🔨 `!ban @kullanici`", value="*(Mod/Yönetici)* Belirtilen kişiyi sunucudan yasaklar.", inline=False)
    embed.add_field(name="🔇 `!sustur @kullanici <süre>`", value="*(Mod/Yönetici)* Belirtilen kişiyi susturur.", inline=False)
    
    embed.set_footer(text="KazeBot | Gelişmiş Ekonomi Sistemi")
    await ctx.send(embed=embed)

# --- !ai Komutu (Güncellenmiş Model) ---
@bot.command(name="ai")
async def ai_sohbet(ctx, *, mesaj: str = None):
    if not mesaj:
        await ctx.send("⚠️ **Lütfen yapay zekaya bir şeyler yaz!** Örnek: `!ai Selam`")
        return

    async with ctx.typing():
        try:
            response = ai_client.models.generate_content(
                model="gemini-3.6-flash",
                contents=mesaj
            )
            if response and response.text:
                await ctx.send(f"🤖 **Yapay Zeka:**\n{response.text}")
        except Exception as e:
            print(f"Hata detayı: {e}")
            await ctx.send("❌ **Beynimde geçici bir hata oluştu, lütfen biraz sonra tekrar dene.**")

# --- !bakiye Komutu ---
@bot.command(name="bakiye")
async def bakiye(ctx):
    kullanici_id = ctx.author.id
    tl = cuzdanlar.get(kullanici_id, 0.0)
    dolar = dolar_cuzdanlari.get(kullanici_id, 0.0)
    euro = euro_cuzdanlari.get(kullanici_id, 0.0)
    user_altin = altinlar.get(kullanici_id, {"gram": 0, "ceyrek": 0, "yarim": 0, "tam": 0})

    await ctx.send(
        f"💼 **{ctx.author.name} adlı kullanıcının bakiyesi:**\n"
        f"• Nakit Para: **{tl:,.2f}₺**\n"
        f"• Döviz: **{dolar:,.2f}$** ve **{euro:,.2f}€**\n"
        f"• Altınlar: **{user_altin['gram']} Gram**, **{user_altin['ceyrek']} Çeyrek**, **{user_altin['yarim']} Yarım**, **{user_altin['tam']} Tam**"
    )

# --- !sunucukasası Komutu ---
@bot.command(name="sunucukasası", aliases=["kasa"])
async def sunucukasasi(ctx):
    toplam_tl = sum(cuzdanlar.values())
    toplam_dolar = sum(dolar_cuzdanlari.values())
    toplam_euro = sum(euro_cuzdanlari.values())
    
    toplam_gram = sum(altin.get("gram", 0) for altin in altinlar.values())
    toplam_ceyrek = sum(altin.get("ceyrek", 0) for altin in altinlar.values())
    toplam_yarim = sum(altin.get("yarim", 0) for altin in altinlar.values())
    toplam_tam = sum(altin.get("tam", 0) for altin in altinlar.values())

    embed = discord.Embed(
        title="🏦 Sunucu Kasası & Toplam Servet Raporu",
        description="Sunucudaki tüm oyuncuların cüzdanlarında bulunan toplam varlıklar:",
        color=discord.Color.brand_green()
    )
    embed.add_field(name="💵 Toplam Nakit TL", value=f"**{toplam_tl:,.2f}₺**", inline=False)
    embed.add_field(name="💵 Toplam Döviz", value=f"• Dolar: **{toplam_dolar:,.2f}$**\n• Euro: **{toplam_euro:,.2f}€**", inline=False)
    embed.add_field(
        name="🪙 Toplam Altınlar", 
        value=f"• Gram: **{toplam_gram}**\n• Çeyrek: **{toplam_ceyrek}**\n• Yarım: **{toplam_yarim}**\n• Tam: **{toplam_tam}**", 
        inline=False
    )
    embed.set_footer(text="KazeBot | Ekonomi Sistemi")
    await ctx.send(embed=embed)

# --- !dolarçevir Komutu ---
@bot.command(name="dolarçevir", aliases=["dolarcevir"])
async def dolarcevir(ctx, yuzde_str: str = "0"):
    kullanici_id = ctx.author.id
    tl_bakiye = cuzdanlar.get(kullanici_id, 0.0)

    if tl_bakiye <= 0:
        await ctx.send("❌ **Cüzdanında hiç TL bulunmuyor!**")
        return

    try:
        temiz_str = yuzde_str.replace("%", "").strip()
        oran = float(temiz_str)
    except ValueError:
        await ctx.send("❌ **Geçersiz oran!** Örn: `!dolarçevir %30`")
        return

    if oran <= 0 or oran > 100:
        await ctx.send("❌ **Oran %1 ile %100 arasında olmalıdır!**")
        return

    harcanacak_tl = tl_bakiye * (oran / 100)
    alinan_dolar = harcanacak_tl / DOLAR_KUR

    cuzdanlar[kullanici_id] = tl_bakiye - harcanacak_tl
    dolar_cuzdanlari[kullanici_id] = dolar_cuzdanlari.get(kullanici_id, 0.0) + alinan_dolar

    await ctx.send(f"💵 **Tebrikler!** Paranın %{oran}'i ({harcanacak_tl:,.2f}₺) bozduruldu. Yeni doların: **{dolar_cuzdanlari[kullanici_id]:,.2f}$**")

# --- !euroçevir Komutu ---
@bot.command(name="euroçevir", aliases=["eurocevir"])
async def eurocevir(ctx, yuzde_str: str = "0"):
    kullanici_id = ctx.author.id
    tl_bakiye = cuzdanlar.get(kullanici_id, 0.0)

    if tl_bakiye <= 0:
        await ctx.send("❌ **Cüzdanında hiç TL bulunmuyor!**")
        return

    try:
        temiz_str = yuzde_str.replace("%", "").strip()
        oran = float(temiz_str)
    except ValueError:
        await ctx.send("❌ **Geçersiz oran!** Örn: `!euroçevir %30`")
        return

    if oran <= 0 or oran > 100:
        await ctx.send("❌ **Oran %1 ile %100 arasında olmalıdır!**")
        return

    harcanacak_tl = tl_bakiye * (oran / 100)
    alinan_euro = harcanacak_tl / EURO_KUR

    cuzdanlar[kullanici_id] = tl_bakiye - harcanacak_tl
    euro_cuzdanlari[kullanici_id] = euro_cuzdanlari.get(kullanici_id, 0.0) + alinan_euro

    await ctx.send(f"💶 **Tebrikler!** Paranın %{oran}'i ({harcanacak_tl:,.2f}₺) bozduruldu. Yeni euron: **{euro_cuzdanlari[kullanici_id]:,.2f}€**")

# --- !dolarbozdur Komutu ---
@bot.command(name="dolarbozdur")
async def dolarbozdur(ctx, miktar: float = 0):
    kullanici_id = ctx.author.id
    sahip_dolar = dolar_cuzdanlari.get(kullanici_id, 0.0)

    if miktar <= 0 or miktar > sahip_dolar:
        await ctx.send(f"❌ **Geçersiz miktar!** Cüzdanında sadece **{sahip_dolar:,.2f}$** bulunuyor.")
        return

    kazanilan_tl = miktar * DOLAR_KUR
    dolar_cuzdanlari[kullanici_id] = sahip_dolar - miktar
    cuzdanlar[kullanici_id] = cuzdanlar.get(kullanici_id, 0.0) + kazanilan_tl

    await ctx.send(f"💵 **{miktar}$** bozduruldu ve cüzdanına **{kazanilan_tl:,.2f}₺** eklendi!")

# --- !eurobozdur Komutu ---
@bot.command(name="eurobozdur")
async def eurobozdur(ctx, miktar: float = 0):
    kullanici_id = ctx.author.id
    sahip_euro = euro_cuzdanlari.get(kullanici_id, 0.0)

    if miktar <= 0 or miktar > sahip_euro:
        await ctx.send(f"❌ **Geçersiz miktar!** Cüzdanında sadece **{sahip_euro:,.2f}€** bulunuyor.")
        return

    kazanilan_tl = miktar * EURO_KUR
    euro_cuzdanlari[kullanici_id] = sahip_euro - miktar
    cuzdanlar[kullanici_id] = cuzdanlar.get(kullanici_id, 0.0) + kazanilan_tl

    await ctx.send(f"💶 **{miktar}€** bozduruldu ve cüzdanına **{kazanilan_tl:,.2f}₺** eklendi!")

# --- Altın Alım Komutları ---
@bot.command(name="gramal")
async def gramal(ctx):
    kullanici_id = ctx.author.id
    bakiye = cuzdanlar.get(kullanici_id, 0.0)
    if bakiye < GRAM_ALTIN_FIYAT:
        await ctx.send(f"❌ Yetersiz bakiye! 1 Gram altın **{GRAM_ALTIN_FIYAT:,.2f}₺**.")
        return
    cuzdanlar[kullanici_id] = bakiye - GRAM_ALTIN_FIYAT
    if kullanici_id not in altinlar:
        altinlar[kullanici_id] = {"gram": 0, "ceyrek": 0, "yarim": 0, "tam": 0}
    altinlar[kullanici_id]["gram"] += 1
    await ctx.send(f"🪙 **1 Gram altın başarıyla satın alındı!**")

@bot.command(name="çeyrekal", aliases=["ceyrekal"])
async def ceyrekal(ctx):
    kullanici_id = ctx.author.id
    bakiye = cuzdanlar.get(kullanici_id, 0.0)
    if bakiye < CEYREK_ALTIN_FIYAT:
        await ctx.send(f"❌ Yetersiz bakiye! 1 Çeyrek altın **{CEYREK_ALTIN_FIYAT:,.2f}₺**.")
        return
    cuzdanlar[kullanici_id] = bakiye - CEYREK_ALTIN_FIYAT
    if kullanici_id not in altinlar:
        altinlar[kullanici_id] = {"gram": 0, "ceyrek": 0, "yarim": 0, "tam": 0}
    altinlar[kullanici_id]["ceyrek"] += 1
    await ctx.send(f"🪙 **1 Çeyrek altın başarıyla satın alındı!**")

@bot.command(name="yarımal", aliases=["yarimal"])
async def yarimal(ctx):
    kullanici_id = ctx.author.id
    bakiye = cuzdanlar.get(kullanici_id, 0.0)
    if bakiye < YARIM_ALTIN_FIYAT:
        await ctx.send(f"❌ Yetersiz bakiye! 1 Yarım altın **{YARIM_ALTIN_FIYAT:,.2f}₺**.")
        return
    cuzdanlar[kullanici_id] = bakiye - YARIM_ALTIN_FIYAT
    if kullanici_id not in altinlar:
        altinlar[kullanici_id] = {"gram": 0, "ceyrek": 0, "yarim": 0, "tam": 0}
    altinlar[kullanici_id]["yarim"] += 1
    await ctx.send(f"🪙 **1 Yarım altın başarıyla satın alındı!**")

@bot.command(name="tamal")
async def tamal(ctx):
    kullanici_id = ctx.author.id
    bakiye = cuzdanlar.get(kullanici_id, 0.0)
    if bakiye < TAM_ALTIN_FIYAT:
        await ctx.send(f"❌ Yetersiz bakiye! 1 Tam altın **{TAM_ALTIN_FIYAT:,.2f}₺**.")
        return
    cuzdanlar[kullanici_id] = bakiye - TAM_ALTIN_FIYAT
    if kullanici_id not in altinlar:
        altinlar[kullanici_id] = {"gram": 0, "ceyrek": 0, "yarim": 0, "tam": 0}
    altinlar[kullanici_id]["tam"] += 1
    await ctx.send(f"🪙 **1 Tam altın başarıyla satın alındı!**")

# --- !parabasma Komutu ---
@bot.command(name="parabasma")
@commands.has_permissions(administrator=True, manage_messages=True)
async def parabasma(ctx, miktar: float = 0):
    if miktar <= 0:
        await ctx.send("❌ **Lütfen basılacak geçerli bir miktar girin!**")
        return
    bugun = date.today()
    kullanici_id = ctx.author.id
    anahtar = (kullanici_id, bugun)
    GUNLUK_LIMIT = 1000000 
    bugun_basilan = gunluk_para_basma.get(anahtar, 0)
    kalan_limit = GUNLUK_LIMIT - bugun_basilan

    if miktar > kalan_limit:
        await ctx.send(f"🚨 **Günlük limitini aştın!** Kalan limit: **{kalan_limit:,.2f} TL**")
        return

    gunluk_para_basma[anahtar] = bugun_basilan + miktar
    cuzdanlar[kullanici_id] = cuzdanlar.get(kullanici_id, 0) + miktar

    global enflasyon_orani, temel_faiz_orani
    enflasyon_orani += (miktar / 1000000) * 0.8
    temel_faiz_orani += (miktar / 2000000) * 0.5

    await ctx.send(f"🖨️ **Matbaa Çalıştırıldı!** Basılan: **{miktar:,.2f}₺**")

@parabasma.error
async def parabasma_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("⛔ **Bu komutu yalnızca Yöneticiler kullanabilir!**")

# --- !kredi Komutu ---
@bot.command(name="kredi")
async def kredi(ctx, miktar: float = 0):
    kullanici_id = ctx.author.id
    if kullanici_id in krediler:
        await ctx.send("⚠️ **Zaten aktif bir kredin var!**")
        return
    if miktar <= 0 or miktar > 100000:
        await ctx.send("❌ **1 TL ile 100.000 TL arasında kredi çekebilirsin!**")
        return
    faiz_tutari = miktar * (temel_faiz_orani / 100)
    toplam_geri_odeme = miktar + faiz_tutari
    son_odeme_tarihi = datetime.now() + timedelta(days=4)
    krediler[kullanici_id] = {"miktar": miktar, "faizli_borc": toplam_geri_odeme, "son_tarih": son_odeme_tarihi}
    cuzdanlar[kullanici_id] = cuzdanlar.get(kullanici_id, 0) + miktar
    await ctx.send(f"💳 **Kredi Onaylandı!** Toplam Geri Ödeme: **{toplam_geri_odeme:,.2f}₺**")

# --- !faiz Komutu ---
@bot.command(name="faiz")
async def faiz(ctx):
    await ctx.send(f"📊 Faiz: **%{temel_faiz_orani:.2f}** | Enflasyon: **%{enflasyon_orani:.2f}**")

# --- !yetkisıralama Komutu ---
@bot.command(name="yetkisıralama", aliases=["yetkisiralama"])
async def yetkisiralama(ctx):
    roller = sorted(ctx.guild.roles, key=lambda r: r.position, reverse=True)
    rol_listesi = [f"{r.mention} (Pozisyon: {r.position})" for r in roller if not r.is_default()]
    if not rol_listesi:
        await ctx.send("❌ **Rol bulunmuyor.**")
        return
    embed = discord.Embed(title="🛡️ Rol Sıralaması", description="\n".join(rol_listesi[:25]), color=discord.Color.gold())
    await ctx.send(embed=embed)

# --- !çalış Komutu ---
@bot.command(name="çalış", aliases=["calis"])
async def calis(ctx, miktar: float = 0):
    if miktar <= 0:
        await ctx.send("❌ **Geçerli bir miktar girin!**")
        return
    kullanici_id = ctx.author.id
    bakiye = cuzdanlar.get(kullanici_id, 0.0)
    if bakiye < miktar:
        await ctx.send("❌ **Yetersiz bakiye!**")
        return
    if random.choice(["kazandi", "kaybetti"]) == "kazandi":
        cuzdanlar[kullanici_id] = bakiye + miktar
        await ctx.send(f"🎉 **Kazandın!** +{miktar:,.2f}₺")
    else:
        cuzdanlar[kullanici_id] = bakiye - miktar
        await ctx.send(f"💸 **Kaybettin!** -{miktar:,.2f}₺")

# --- !günlükyevmiye Komutu ---
@bot.command(name="günlükyevmiye", aliases=["gunlukyevmiye", "yevmiye"])
async def gunlukyevmiye(ctx):
    kullanici_id = ctx.author.id
    bugun = date.today()
    if gunluk_odeme_zamanlari.get(kullanici_id) == bugun:
        await ctx.send("⏳ **Yevmiyeni zaten aldın!**")
        return
    gunluk_odeme_zamanlari[kullanici_id] = bugun
    cuzdanlar[kullanici_id] = cuzdanlar.get(kullanici_id, 0.0) + 500.0
    await ctx.send("☀️ **500.00₺ yevmiyen eklendi!**")

# --- !aylıkpara Komutu ---
@bot.command(name="aylıkpara", aliases=["aylikpara", "maas"])
async def aylikpara(ctx):
    kullanici_id = ctx.author.id
    simdi = datetime.now()
    yil_ay = (simdi.year, simdi.month)
    if aylik_odeme_zamanlari.get(kullanici_id) == yil_ay:
        await ctx.send("⏳ **Maaşını zaten aldın!**")
        return
    aylik_odeme_zamanlari[kullanici_id] = yil_ay
    cuzdanlar[kullanici_id] = cuzdanlar.get(kullanici_id, 0.0) + 15000.0
    await ctx.send("💰 **15,000.00₺ maaşın yatırıldı!**")

# --- !ban Komutu ---
@bot.command(name="ban")
@commands.has_permissions(administrator=True, ban_members=True)
async def ban(ctx, hedef: discord.Member = None, *, sebep: str = "Belirtilmemiş"):
    if not hedef:
        await ctx.send("❌ **Yasaklanacak kişiyi etiketleyin!**")
        return
    try:
        await hedef.ban(reason=sebep)
        await ctx.send(f"🔨 **{hedef.mention} yasaklandı!**")
    except Exception as e:
        await ctx.send("❌ Kullanıcı yasaklanamadı.")

@ban.error
async def ban_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("⛔ **Yetkiniz yok!**")

# --- !sustur Komutu ---
@bot.command(name="sustur", aliases=["mute"])
@commands.has_permissions(administrator=True, manage_roles=True)
async def sustur(ctx, hedef: discord.Member = None, sure: str = "10m", *, sebep: str = "Belirtilmemiş"):
    if not hedef:
        await ctx.send("❌ **Susturulacak kişiyi belirtin!**")
        return
    saniye = 600
    try:
        birim = sure[-1]
        deger = int(sure[:-1])
        if birim == "s": saniye = deger
        elif birim == "m": saniye = deger * 60
        elif birim == "h": saniye = deger * 3600
        elif birim == "d": saniye = deger * 86400
    except:
        pass
    bitis_zamani = datetime.utcnow() + timedelta(seconds=saniye)
    try:
        await hedef.timeout(bitis_zamani, reason=sebep)
        await ctx.send(f"🔇 **{hedef.mention} susturuldu!**")
    except Exception as e:
        await ctx.send("❌ Kullanıcı susturulamadı.")

@sustur.error
async def sustur_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("⛔ **Yetkiniz yok!**")

# --- BOTU BAŞLAT ---
if __name__ == "__main__":
    keep_alive()
    bot.run(DISCORD_TOKEN)