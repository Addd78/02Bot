import os
import random
from datetime import datetime

import discord
from discord.ext import tasks
from discord.ui import Button, View

from core.bot import bot
from core.config import BONUS_TRACKER_FILE, BOOSTER_STATE_FILE, MESSAGES_FILE, log_boosters
from core.data import ajouter_carte_pokedex, liste_cartes
from core.utils import create_small_embed, get_emoji, load_json, save_json, send_log


booster_state = load_json(BOOSTER_STATE_FILE)
messages = load_json(MESSAGES_FILE)
bonus_tracker = load_json(BONUS_TRACKER_FILE)

def reset_boosters():
    global booster_state
    booster_state = {}
    save_json(BOOSTER_STATE_FILE, booster_state)

def reset_messages():
    global messages
    messages = {}
    save_json(MESSAGES_FILE, messages)

def reset_bonus_tracker():
    global bonus_tracker
    bonus_tracker = {}
    save_json(BONUS_TRACKER_FILE, bonus_tracker)

nb_cartes = 1
n_message = 40

def generer_booster(nb_cartes=1):
    cartes_booster = []
    rarete_dict = {}

    for carte, data in liste_cartes.items():
        if data.get("obtensible", True):
            rarete = data["rarete"]
            if rarete not in rarete_dict:
                rarete_dict[rarete] = data["taux"]

    rarete_list = list(rarete_dict.keys())
    rarete_probs = [rarete_dict[r] for r in rarete_list]

    for _ in range(nb_cartes):
        if not rarete_list:
            break

        rarete_tiree = random.choices(rarete_list, weights=rarete_probs, k=1)[0]

        cartes_possibles = [c for c, data in liste_cartes.items() if data["rarete"] == rarete_tiree and data.get("obtensible", True)]

        if cartes_possibles:
            carte_finale = random.choice(cartes_possibles)
            cartes_booster.append(carte_finale)

    return cartes_booster

class BoosterView(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Ouvrir un booster", style=discord.ButtonStyle.red, custom_id="open_booster")
    async def open_booster(self, interaction: discord.Interaction, button: Button):
        user_id = str(interaction.user.id)

        USERS_BOOSTER_INFINI = {"781524251332182016", "778257756175073320", "829287526674071552"}

        if user_id not in USERS_BOOSTER_INFINI:
            booster_state.setdefault(user_id, 0)

            if booster_state[user_id] >= 1:
                embed = create_small_embed("Vous avez atteint la limite de boosters pour aujourd'hui. Revenez demain !")
                await interaction.response.send_message(embed=embed, ephemeral=True)
                return

            booster_state[user_id] += 1
            save_json(BOOSTER_STATE_FILE, booster_state)

        cartes = generer_booster()

        if not cartes:
            embed = create_small_embed("❌ Aucune carte n'a été générée. Vérifiez la configuration des cartes.")
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return

        files = []
        embed = discord.Embed(title="Boosters Ouvert !", color=0xCC0000)
        embed.description = "🎰 Voici les cartes que vous avez obtenues :"

        for carte in cartes:
            ajouter_carte_pokedex(user_id, carte)
            carte_info = liste_cartes.get(carte, {})
            rarete = carte_info.get("rarete", "Inconnue")
            image_path = carte_info.get("image")

            embed.add_field(name=carte, value=f"**💠 Rareté :** {rarete}", inline=False)

            if image_path and os.path.exists(image_path):
                file = discord.File(image_path, filename=os.path.basename(image_path))
                files.append(file)

        await interaction.response.send_message(embed=embed, files=files, ephemeral=True)
        await send_log(log_boosters, f"🎁 {interaction.user.mention} a ouvert un booster et a obtenu : {', '.join(cartes)}.")


@bot.tree.command()
@discord.app_commands.checks.has_any_role(1268819297099186209, 1098706472726188172, 1337818353846194227)
async def send_panel_boosters(interaction):
    """Envoyer le panel d'ouverture de boosters"""
    embed = discord.Embed(title="Bienvenue sur le Panel d'ouverture des Boosters ✨ ", color=0xCC0000)
    embed.description = "** Voici les différentes raretés des cartes : **"
    embed.add_field(name="⚫ 𝐂𝐨𝐦𝐦𝐨𝐧", value="``` 65.8% ```", inline=False)
    embed.add_field(name="🟢 𝐔𝐧𝐜𝐨𝐦𝐦𝐨𝐧", value="``` 28% ``` ", inline=False)
    embed.add_field(name="🔵 𝐑𝐚𝐫𝐞", value=" ``` 10% ```", inline=False)
    embed.add_field(name="🟣 𝐄𝐩𝐢𝐜", value="``` 5% ```", inline=False)
    embed.add_field(name="🟠 𝐋𝐞𝐠𝐞𝐧𝐝𝐚𝐫𝐲", value="``` 1% ```", inline=False)
    embed.add_field(name="🔴 𝐔𝐥𝐭𝐫𝐚", value="``` 0.1% ```", inline=False)
    view = BoosterView()
    await interaction.response.send_message(embed=embed, view=view)

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    user_id = str(message.author.id)
    messages.setdefault(user_id, 0)
    messages[user_id] += 1
    save_json(MESSAGES_FILE, messages)

    await bot.process_commands(message)

@tasks.loop(minutes=15)
async def check_message_activity():
    log_activity=bot.get_channel(1337839147611717674)
    for user_id, count in messages.items():
        if count >= n_message:
            if user_id not in bonus_tracker or not bonus_tracker[user_id]:
                bonus_tracker[user_id] = True
                save_json(BONUS_TRACKER_FILE, bonus_tracker)

                booster_state.setdefault(user_id, 0)

                if booster_state[user_id] > 0:
                    booster_state[user_id] -= 1
                    save_json(BOOSTER_STATE_FILE, booster_state)
                    embed=create_small_embed(f"Vous pouvez ouvrir un booster bonus grâce à votre activité. Félicitations ! {get_emoji('boostspin')}")
                else:
                    cartes = generer_booster()
                    for carte in cartes:
                        ajouter_carte_pokedex(user_id, carte)
                    user = await bot.fetch_user(int(user_id))
                    embed = discord.Embed(title="Félicitations !", color=0xCC0000)
                    embed.description = "✨ Vous avez reçu un booster bonus grâce à votre activité ! Voici les cartes obtenues :"
                    for carte in cartes:
                        embed.add_field(name=carte, value=f"Rareté : {liste_cartes[carte]['rarete']}", inline=False)
                    await user.send(embed=embed)

                user = await bot.fetch_user(int(user_id))
                await user.send(embed=embed)
                embed=create_small_embed(f"{user.mention} à reçu un booster supplémentaire")
                await log_activity.send(embed=embed)

RESET_TRACKER_FILE = "reset_tracker.json"
reset_tracker = load_json(RESET_TRACKER_FILE)

def mark_as_reset(key):
    reset_tracker[key] = True
    save_json(RESET_TRACKER_FILE, reset_tracker)

def has_been_reset(key):
    return reset_tracker.get(key, False)

def reset_reset_tracker():
    global reset_tracker
    reset_tracker = {}
    save_json(RESET_TRACKER_FILE, reset_tracker)

@tasks.loop(minutes=20)
async def reset_booster_task():
    now = datetime.now()
    if 0 <= now.hour < 1:
        if not has_been_reset("boosters"):
            reset_boosters()
            mark_as_reset("boosters")
        if not has_been_reset("messages"):
            reset_messages()
            mark_as_reset("messages")
        if not has_been_reset("bonus_tracker"):
            reset_bonus_tracker()
            mark_as_reset("bonus_tracker")

@tasks.loop(minutes=15)
async def reset_reset_tracker_task():
    now = datetime.now()
    if 10 <= now.hour < 11:
        reset_reset_tracker()
