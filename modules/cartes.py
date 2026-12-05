import os

import discord
from discord import app_commands
from discord.ui import Button, View

from core.bot import bot
from core.config import LISTE_CARTES_FILE, POKEDEX_FILE, RARETES, RARETES_POSSIBLES, logs_admins
from core.data import liste_cartes, pokedex_user
from core.utils import create_small_embed, get_emoji, load_json, save_json


class CartePagination(View):
    def __init__(self, interaction, cartes):
        super().__init__(timeout=120)
        self.interaction = interaction
        self.cartes = list(cartes.items())
        self.index = 0

        self.previous_button = Button(label="◀️", style=discord.ButtonStyle.primary, custom_id="previous")
        self.next_button = Button(label="▶️", style=discord.ButtonStyle.primary, custom_id="next")

        self.previous_button.callback = self.previous_card
        self.next_button.callback = self.next_card

        self.update_buttons()
        self.add_item(self.previous_button)
        self.add_item(self.next_button)

    async def update_message(self, interaction=None):
        carte_nom, carte_info = self.cartes[self.index]
        rarete = carte_info["rarete"]
        image_path = carte_info["image"]

        nombre_possesseurs = sum(1 for user in pokedex_user.values() if carte_nom in user)

        embed = discord.Embed(
            title=f"Carte : {carte_nom}",
            description=f"**Rareté** : {rarete}\n**Possédée par** : {nombre_possesseurs} personne(s)",
            color=discord.Color.gold()
        )

        file = None
        if image_path and os.path.exists(image_path):
            file = discord.File(image_path, filename=os.path.basename(image_path))
            embed.set_image(url=f"attachment://{os.path.basename(image_path)}")

        self.update_buttons()

        if interaction:
            await interaction.response.defer()
            if file:
                await interaction.edit_original_response(embed=embed, attachments=[file], view=self)
            else:
                await interaction.edit_original_response(embed=embed, view=self)
        else:
            if file:
                await self.interaction.edit_original_response(embed=embed, attachments=[file], view=self)
            else:
                await self.interaction.edit_original_response(embed=embed, view=self)

    def update_buttons(self):
        total_cartes = len(self.cartes)
        self.previous_button.label = f"◀️ {self.index + 1}/{total_cartes}"
        self.next_button.label = f"{self.index + 2}/{total_cartes} ▶️"
        self.previous_button.disabled = self.index == 0
        self.next_button.disabled = self.index == total_cartes - 1

    async def previous_card(self, interaction: discord.Interaction):
        if interaction.user.id != self.interaction.user.id:
            await interaction.response.send_message("Ce menu ne vous appartient pas !", ephemeral=True)
            return

        self.index -= 1
        await self.update_message(interaction)

    async def next_card(self, interaction: discord.Interaction):
        if interaction.user.id != self.interaction.user.id:
            await interaction.response.send_message("Ce menu ne vous appartient pas !", ephemeral=True)
            return

        self.index += 1
        await self.update_message(interaction)


@bot.tree.command()
@discord.app_commands.checks.has_any_role(1268819297099186209, 1098706472726188172, 1337818353846194227)
async def masse_add(interaction: discord.Interaction, carte: str):
    """Ajoute une carte à tous les utilisateurs ayant un Pokédex enregistré."""

    if carte not in liste_cartes:
        embed = create_small_embed(f"❌ La carte **{carte}** n'existe pas dans la liste des cartes.")
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    total_ajoutes = 0

    for user_id in pokedex_user:
        if carte in pokedex_user[user_id]:
            pokedex_user[user_id][carte] += 1
        else:
            pokedex_user[user_id][carte] = 1
        total_ajoutes += 1

    save_json(POKEDEX_FILE, pokedex_user)
    embed = create_small_embed(f"✅ La carte **{carte}** a été ajoutée à **{total_ajoutes}** utilisateurs ayant un Pokédex.")
    await interaction.response.send_message(embed=embed, ephemeral=True)

    log = bot.get_channel(logs_admins)
    if log:
        log_embed = create_small_embed(f"📢 **Ajout en masse**\n🃏 **Carte ajoutée** : {carte}\n👥 **Nombre d'utilisateurs affectés** : {total_ajoutes}\n👤 **Action effectuée par** : {interaction.user.mention}")
        await log.send(embed=log_embed)
    else:
        print("⚠️ Erreur : Impossible d'envoyer le log, canal introuvable.")


@bot.tree.command()
@app_commands.describe(rarete="Choisissez une rareté (Common, Uncommon, Rare, Epic, Legendary, Ultra, Tout)")
async def cartes_dispo(interaction: discord.Interaction, rarete: str):
    """Afficher la liste des cartes disponibles d'une certaine rareté."""
    rarete = rarete.capitalize()
    if rarete not in RARETES_POSSIBLES:
        embed = create_small_embed(f"⚠️ Rareté invalide ! Les raretés possibles sont : {', '.join(RARETES_POSSIBLES)}.")
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    cartes_disponibles = load_json(LISTE_CARTES_FILE)

    if rarete != "Tout":
        cartes_filtrees = {nom: data for nom, data in cartes_disponibles.items() if data["rarete"] == rarete and data.get("obtensible", True)}
    else:
        cartes_filtrees = cartes_disponibles

    if not cartes_filtrees:
        embed = create_small_embed(f"Aucune carte trouvée pour la rareté `{rarete}`.")
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    view = CartePagination(interaction, cartes_filtrees)
    await interaction.response.send_message(f"📜 Cartes disponibles pour `{rarete}` :", ephemeral=True, view=view)
    await view.update_message()


@bot.tree.command()
@discord.app_commands.checks.has_any_role(1268819297099186209, 1098706472726188172, 1337818353846194227)
async def add_carte(interaction: discord.Interaction, nom: str, rarete: str, image: discord.Attachment):
    """Ajouter une carte à la liste des cartes obtensibles"""
    if rarete not in RARETES:
        await interaction.response.send_message(
            f"Rareté invalide ! Les raretés possibles sont : {', '.join(RARETES.keys())}",
            ephemeral=True
        )
        return
    if not image.content_type.startswith("image/"):
        await interaction.response.send_message(
            "Le fichier fourni n'est pas une image valide.",
            ephemeral=True
        )
        return
    image_path = f"./{nom.replace(' ', '_').lower()}.png"
    await image.save(image_path)

    liste_cartes[nom] = {
        "rarete": rarete,
        "taux": RARETES[rarete],
        "image": image_path,
        "obtensible": True
    }
    save_json(LISTE_CARTES_FILE, liste_cartes)

    embed = discord.Embed(
        title="Nouvelle carte ajoutée !",
        description=f"**Nom** : {nom}\n**Rareté** : {rarete}",
        color=0xCC0000
    )
    embed.set_image(url=f"attachment://{image_path}")
    await interaction.response.send_message(embed=embed, ephemeral=True)

    log = bot.get_channel(logs_admins)
    if log:
        log_embed = create_small_embed(f"📜 **Nouvelle carte ajoutée**\n🃏 **Nom** : {nom}\n💎 **Rareté** : {rarete}\n👤 **Ajouté par** : {interaction.user.mention}")
        await log.send(embed=log_embed)
    else:
        print("⚠️ Erreur : Impossible d'envoyer le log, canal introuvable.")


@bot.tree.command()
@discord.app_commands.checks.has_any_role(1268819297099186209, 1098706472726188172, 1337818353846194227)
async def give_carte(interaction: discord.Interaction, user: discord.Member, nom_carte: str):
    """
    Permet aux administrateurs d'ajouter une carte au Pokédex d'un membre.
    """
    user_id = str(user.id)

    if user_id not in pokedex_user:
        pokedex_user[user_id] = {}

    if nom_carte in pokedex_user[user_id]:
        pokedex_user[user_id][nom_carte] += 1
    else:
        pokedex_user[user_id][nom_carte] = 1

    save_json(POKEDEX_FILE, pokedex_user)

    embed = create_small_embed(f"**{nom_carte}** a été ajoutée au Pokédex de {user.mention}.")
    await interaction.response.send_message(embed=embed, ephemeral=True)
    embed=create_small_embed(f"{interaction.user.mention} a donné la carte **{nom_carte}** à {user.mention}.")
    log=bot.get_channel(logs_admins)
    await log.send(embed=embed)


@bot.tree.command()
@discord.app_commands.checks.has_any_role(1268819297099186209, 1098706472726188172, 1337818353846194227)
async def remove_carte(interaction: discord.Interaction, user: discord.Member, nom_carte: str):
    """
    Permet aux administrateurs de retirer une carte du Pokédex d'un membre.
    """
    user_id = str(user.id)

    if user_id not in pokedex_user or nom_carte not in pokedex_user[user_id]:
        embed = discord.Embed(
            title="Erreur",
            description=f"{user.mention} ne possède pas la carte **{nom_carte}**.",
            color=discord.Color.red()
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    if pokedex_user[user_id][nom_carte] > 1:
        pokedex_user[user_id][nom_carte] -= 1
    else:
        del pokedex_user[user_id][nom_carte]

    save_json(POKEDEX_FILE, pokedex_user)

    embed = create_small_embed(f"**{nom_carte}** a été retirée du Pokédex de {user.mention} par {interaction.user.mention}")
    await interaction.response.send_message(embed=embed, ephemeral=True)
    log=bot.get_channel(logs_admins)
    await log.send(embed=embed)


@bot.tree.command()
@discord.app_commands.checks.has_any_role(1268819297099186209, 1098706472726188172, 1337818353846194227)
async def delete_carte(interaction: discord.Interaction, nom: str):
    """Désactive une carte de la liste des cartes obtensibles et change sa rareté en 'Inestimable'"""
    if nom in liste_cartes:
        liste_cartes[nom]["obtensible"] = False
        liste_cartes[nom]["rarete"] = "Inestimable"
        save_json(LISTE_CARTES_FILE, liste_cartes)

        embed = create_small_embed(f"🛑 La carte **{nom}** ne peut plus être obtenue et est maintenant **Inestimable**.")
        await interaction.response.send_message(embed=embed, ephemeral=True)

        log = bot.get_channel(logs_admins)
        if log:
            log_embed = create_small_embed(
                f"🚫 **Carte désactivée**\n"
                f"🃏 **Nom** : {nom}\n"
                f"🔒 **Nouvelle rareté** : Inestimable\n"
                f"👤 **Action effectuée par** : {interaction.user.mention}"
            )
            await log.send(embed=log_embed)
        else:
            print("⚠️ Erreur : Impossible d'envoyer le log, canal introuvable.")
    else:
        embed = create_small_embed(f"❌ La carte **{nom}** n'existe pas dans la liste.")
        await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command()
async def chercher_carte(interaction, *, nom_carte: str):
    """Chercher une carte parmis tout les membres"""
    possesseurs = [f"<@{user_id}>" for user_id, cartes in pokedex_user.items() if nom_carte in cartes]
    if possesseurs:
        embed=create_small_embed(f"Les membres possédant '{nom_carte}' sont : {', '.join(possesseurs)}")
        await interaction.response.send_message(embed=embed, ephemeral=True)
    else:
        embed=create_small_embed(f"Personne ne possède la carte '{nom_carte}'. {get_emoji('error')}")
        await interaction.response.send_message(embed=embed, ephemeral=True)
