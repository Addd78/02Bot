import os

import discord
from discord.ext import tasks
from discord.ui import Button, View

from core.bot import bot
from core.config import POKEDEX_FILE, backup_deck, logs_admins
from core.data import liste_cartes, pokedex_user
from core.utils import create_small_embed, get_emoji, save_json


class DeckPagination(View):
    def __init__(self, user_id, cartes, interaction):
        super().__init__(timeout=120)
        self.user_id = user_id
        self.cartes = cartes
        self.index = 0
        self.interaction = interaction

        self.previous_button = Button(label="◀️", style=discord.ButtonStyle.primary, custom_id="previous")
        self.next_button = Button(label="▶️", style=discord.ButtonStyle.primary, custom_id="next")

        self.previous_button.callback = self.previous_card
        self.next_button.callback = self.next_card

        self.update_buttons()

        self.add_item(self.previous_button)
        self.add_item(self.next_button)

    async def update_message(self, interaction=None):
        carte, quantite = list(self.cartes.items())[self.index]
        carte_info = liste_cartes.get(carte, {})
        image_path = carte_info.get("image")

        embed = discord.Embed(
            title=f"Carte : {carte}",
            description=f"Quantité : x{quantite}\nRareté : {carte_info.get('rarete', 'Inestimable')}",
            color=0xCC0000,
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
        self.previous_button.disabled = self.index == 0
        self.next_button.disabled = self.index == len(self.cartes) - 1

    async def previous_card(self, interaction: discord.Interaction):
        self.index -= 1
        await self.update_message(interaction)

    async def next_card(self, interaction: discord.Interaction):
        self.index += 1
        await self.update_message(interaction)


@bot.tree.command()
async def o2deck(interaction: discord.Interaction):
    """Afficher son Pokédex sous forme de livre interactif."""
    user_id = str(interaction.user.id)

    if user_id not in pokedex_user or not pokedex_user[user_id]:
        embed = create_small_embed("Votre Pokédex est vide ! Ouvrez des boosters pour obtenir des cartes.")
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    view = DeckPagination(user_id, pokedex_user[user_id], interaction)

    await interaction.response.send_message("📖 Voici votre Pokédex :", ephemeral=True, view=view)
    await view.update_message()

@bot.tree.command()
@discord.app_commands.checks.has_any_role(1268819297099186209, 1098706472726188172, 1337818353846194227)
async def user(interaction, member: discord.Member):
    """Afficher les cartes d'un membre"""
    user_id = str(member.id)

    if user_id not in pokedex_user or not pokedex_user[user_id]:
        await interaction.response.send_message(f"Le Pokédex de {member.display_name} est vide ! {get_emoji('Arrow')}", ephemeral=True)
        return

    user_pokedex = pokedex_user[user_id]
    embed = discord.Embed(title=f"Pokédex de {member.display_name} 🕹️", color=0xCC0000)

    for carte, quantite in user_pokedex.items():
        embed.add_field(name=carte, value=f"x{quantite}", inline=False)

    await interaction.response.send_message(embed=embed)

@tasks.loop(hours=1)
async def backup_pokedex():
    channel = bot.get_channel(backup_deck)
    if channel:
        file = discord.File(POKEDEX_FILE, filename="pokedex.json")
        await channel.send("📂 Sauvegarde du Pokédex automatique :", file=file)

@bot.tree.command()
@discord.app_commands.checks.has_any_role(1268819297099186209, 1098706472726188172, 1337818353846194227)
async def reset(interaction: discord.Interaction, user: discord.Member):
    """
    Réinitialise le Pokédex d'un utilisateur.
    """
    user_id = str(user.id)

    if user_id in pokedex_user:
        del pokedex_user[user_id]
        save_json(POKEDEX_FILE, pokedex_user)

        embed = create_small_embed(f"Le Pokédex de {user.mention} a été réinitialisé avec succès. {get_emoji('blackcheck')}")
        embed_log = f"⚠️ {interaction.user.mention} a réinitialisé le Pokédex de {user.mention}."
        guild=interaction.guild
        log=guild.get_channel(logs_admins)
        await log.send(embed=embed_log)
    else:
        embed = create_small_embed(f"{user.mention} n'a pas de Pokédex à réinitialiser.{get_emoji('error')}")

    await interaction.response.send_message(embed=embed, ephemeral=True)
