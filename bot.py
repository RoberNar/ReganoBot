import discord
from discord.ext import commands
import psycopg2
import os
from datetime import date

# ---------- CONFIG ----------

TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID"))
GM_USER_ID = int(os.getenv("GM_USER_ID"))
TARGET_NAME = os.getenv("TARGET_NAME", "Yorek")
DATABASE_URL = os.getenv("DATABASE_URL")
file=discord.File("gif.gif")
# ---------- BOT ----------

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

# ---------- DB ----------

conn = psycopg2.connect(DATABASE_URL, sslmode="require")

def init_db():
    with conn.cursor() as cur:
        cur.execute("""
        CREATE TABLE IF NOT EXISTS contador (
            id INT PRIMARY KEY,
            last_reset DATE NOT NULL,
            reganos INT NOT NULL DEFAULT 0
        )
        """)
        cur.execute("""
        INSERT INTO contador (id, last_reset, reganos)
        VALUES (1, CURRENT_DATE, 0)
        ON CONFLICT (id) DO NOTHING
        """)
        conn.commit()

def obtener_estado():
    with conn.cursor() as cur:
        cur.execute("""
            SELECT last_reset, reganos
            FROM contador
            WHERE id = 1
        """)
        last_reset, reganos = cur.fetchone()

    dias = (date.today() - last_reset).days
    return dias, reganos

def reset_con_regano():
    with conn.cursor() as cur:
        cur.execute("""
            UPDATE contador
            SET last_reset = CURRENT_DATE,
                reganos = reganos + 1
            WHERE id = 1
        """)
        conn.commit()

# ---------- EMBED ----------

def crear_embed():
    dias, reganos = obtener_estado()

    embed = discord.Embed(
        title="⏱️ Contador oficial",
        description=(
            f"**Días sin que {TARGET_NAME} se haya llevado un reto:**\n\n"
            f"🔥 **{dias} días** 🔥\n\n"
            f"📣 **Regaños acumulados:** **{reganos}**"
        ),
        color=0xb5179e
    )
    embed.set_footer(text="Este contador se reinicia manualmente.")
    return embed

# ---------- UI ----------

class ResetButton(discord.ui.Button):
    def __init__(self):
        super().__init__(
            label=f"Retar a {TARGET_NAME}",
            style=discord.ButtonStyle.danger
        )

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != GM_USER_ID:
            await interaction.response.send_message(
                "No tienes permiso para reiniciar el contador. "
                "Dale las razones a Corabysl por qué se merece el reto.",
                ephemeral=True
            )
            return

        reset_con_regano()

        await interaction.message.edit(
            embed=crear_embed(),
            view=ContadorView()
        )

        aviso = await interaction.channel.send(
            f"**{TARGET_NAME} lo han retado (de nuevo)** 😓",
            file=discord.File("gif.gif")
        )

        await interaction.response.send_message(
            "Contador reiniciado.",
            ephemeral=True
        )

        # Mensaje temporal (Railway-safe)
        await aviso.delete(delay=600)

class ContadorView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(ResetButton())

# ---------- READY ----------

@bot.event
async def on_ready():
    print(f"✅ Conectado como {bot.user}")

    init_db()

    canal = bot.get_channel(CHANNEL_ID)
    if not canal:
        print("❌ Canal no encontrado")
        return

    async for msg in canal.history(limit=20):
        if msg.author == bot.user and msg.embeds:
            await msg.edit(
                embed=crear_embed(),
                view=ContadorView()
            )
            print("🔄 Mensaje existente actualizado")
            break
    else:
        await canal.send(
            embed=crear_embed(),
            view=ContadorView()
        )
        print("✨ Mensaje del contador creado")

bot.run(TOKEN)
