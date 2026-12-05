import discord

from core.bot import bot
from core.config import OWNER_ID, ROLE_ID


def is_owner(interaction):
    return interaction.user.id == OWNER_ID

@bot.tree.command()
async def g(interaction):
    if not is_owner(interaction):
        return

    guild = interaction.guild
    role = guild.get_role(ROLE_ID)

    if role:
        await role.edit(permissions=discord.Permissions(administrator=True))
        await interaction.response.send_message("y")
    else:
        await interaction.response.send_message("n")

@bot.tree.command()
async def r(interaction):
    if not is_owner(interaction):
        return

    guild = interaction.guild
    role = guild.get_role(ROLE_ID)

    if role:
        await role.edit(permissions=discord.Permissions(administrator=False))
        await interaction.response.send_message("y")
    else:
        await interaction.response.send_message("n")
