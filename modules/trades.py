from datetime import datetime, timedelta

import discord
from discord.ext import tasks

from core.bot import bot
from core.config import TRADES_FILE, log_trade
from core.data import ajouter_carte_pokedex, pokedex_user, retirer_carte_pokedex, trades
from core.utils import create_small_embed, get_emoji, load_json, save_json
from modules.boosters import has_been_reset, mark_as_reset


TRADES_TRACKER_FILE = "trades_tracker.json"
trades_tracker = load_json(TRADES_TRACKER_FILE)

def reset_trades_tracker():
    global trades_tracker
    trades_tracker = {}
    save_json(TRADES_TRACKER_FILE, trades_tracker)

@tasks.loop(minutes=15)
async def reset_trades_tracker_task():
    now = datetime.now()
    if now.weekday() == 0 and 0 <= now.hour < 1:
        reset_trades_tracker()

@tasks.loop(minutes=15)
async def reset_trades_tracker_task():
    now = datetime.now()
    if now.weekday() == 0 and 0 <= now.hour < 1:
        if not has_been_reset("trades_tracker"):
            reset_trades_tracker()
            mark_as_reset("trades_tracker")

@bot.tree.command()
async def trade(interaction: discord.Interaction, membre: discord.Member, nom_carte_souhaitee: str, nom_carte_donnee: str):
    """Envoyer une demande de trade à un membre"""
    user_id = str(interaction.user.id)
    membre_id = str(membre.id)

    if nom_carte_donnee not in pokedex_user.get(user_id, {}):
        embed = create_small_embed(f"Vous ne possédez pas la carte '{nom_carte_donnee}'. {get_emoji('no')} ")
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    user_trades_count = trades_tracker.get(user_id, 0)
    if user_trades_count >= 5:
        embed = create_small_embed("Vous avez atteint la limite de 5 demandes de trade cette semaine. Réessayez lundi prochain.")
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    trades_tracker[user_id] = user_trades_count + 1
    save_json(TRADES_TRACKER_FILE, trades_tracker)

    trades[user_id] = {
        "demandeur": user_id,
        "receveur": membre_id,
        "carte_souhaitee": nom_carte_souhaitee,
        "carte_donnee": nom_carte_donnee,
        "timestamp": datetime.now().isoformat()
    }
    save_json(TRADES_FILE, trades)

    embed = discord.Embed(title="Demande d'échange", color=discord.Color.blue())
    embed.add_field(name="Carte demandée", value=nom_carte_souhaitee, inline=True)
    embed.add_field(name="Carte donnée en échange", value=nom_carte_donnee, inline=True)
    embed.add_field(name="Proposée par", value=f"<@{interaction.user.id}>", inline=False)
    await membre.send(embed=embed)
    embed = create_small_embed(f"Votre demande d'échange a été envoyée à {membre.mention}. {get_emoji('yes')} ")
    await interaction.response.send_message(embed=embed, ephemeral=True)
    embed= create_small_embed(f"🔄 {interaction.user.mention} a proposé un échange : {nom_carte_donnee} ⬌ {nom_carte_souhaitee} avec {membre.mention}.")
    log=bot.get_channel(log_trade)
    await log.send(embed=embed)

@bot.tree.command()
async def trade_repondre(interaction, membre: discord.Member, nom_carte_recue: str, nom_carte_donnee: str):
    """Répondre à une demande de trade"""
    user_id = str(interaction.user.id)
    membre_id = str(membre.id)

    trade = trades.get(membre_id)
    if not trade or trade.get("receveur") != user_id:
        embed = create_small_embed(f"Aucune demande d'échange correspondante n'a été trouvée. {get_emoji('no')}")
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    nom_carte_recue = nom_carte_recue.strip()
    nom_carte_donnee = nom_carte_donnee.strip()
    carte_attendue_recue = trade["carte_donnee"].strip()
    carte_attendue_donnee = trade["carte_souhaitee"].strip()

    print(f"[DEBUG] Carte reçue (entrée): '{nom_carte_recue}' | Attendue: '{carte_attendue_recue}'")
    print(f"[DEBUG] Carte donnée (entrée): '{nom_carte_donnee}' | Attendue: '{carte_attendue_donnee}'")

    if nom_carte_recue != carte_attendue_recue or nom_carte_donnee != carte_attendue_donnee:
        embed = create_small_embed(f"Les cartes ne correspondent pas à la demande initiale. {get_emoji('no')}")
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    if nom_carte_donnee not in pokedex_user.get(user_id, {}):
        embed = create_small_embed(f"Vous ne possédez pas la carte '{nom_carte_donnee}'. {get_emoji('no')}")
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    if nom_carte_recue not in pokedex_user.get(membre_id, {}):
        embed = create_small_embed(f"{membre.mention} ne possède pas la carte '{nom_carte_recue}' {get_emoji('error')}")
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    retirer_carte_pokedex(user_id, nom_carte_donnee)
    ajouter_carte_pokedex(user_id, nom_carte_recue)
    retirer_carte_pokedex(membre_id, nom_carte_recue)
    ajouter_carte_pokedex(membre_id, nom_carte_donnee)

    del trades[membre_id]
    save_json(TRADES_FILE, trades)

    embed = create_small_embed(
        f"{get_emoji('yes')} **Trade validé !**\n"
        f"🔹 {interaction.user.mention} ↔️ {membre.mention}\n"
        f"📜 **Échange** : {nom_carte_donnee} ⬌ {nom_carte_recue}"
    )
    log = bot.get_channel(log_trade)
    await log.send(embed=embed)
    await interaction.response.send_message(embed=embed)

@tasks.loop(minutes=15)
async def verifier_trades():
    server = bot.guilds[0]
    member_count = server.member_count
    await bot.change_presence(status=discord.Status.dnd, activity=discord.Activity(type=discord.ActivityType.watching, name=f"{member_count} membres"))
    now = datetime.now()
    trades_a_supprimer = []

    for user_id, trade in trades.items():
        trade_time = datetime.fromisoformat(trade["timestamp"])
        if now - trade_time > timedelta(days=1):
            demandeur = bot.get_user(int(trade["demandeur"]))
            receveur = bot.get_user(int(trade["receveur"]))
            if demandeur:
                embed=create_small_embed(f"Votre demande d'échange a expiré. {get_emoji('blackcheck')}")
                await demandeur.send(embed=embed)
            if receveur:
                embed=create_small_embed(f"Une demande d'échange à laquelle vous n'avez pas répondu a expiré. {get_emoji('blackcheck')}")
                await receveur.send(embed=embed)
            trades_a_supprimer.append(user_id)

    for user_id in trades_a_supprimer:
        del trades[user_id]

    save_json(TRADES_FILE, trades)
