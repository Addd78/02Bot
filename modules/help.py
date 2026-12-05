import discord

from core.bot import bot


@bot.tree.command()
async def help(interaction: discord.Interaction):
    """
    Affiche la liste des commandes synchronisées.
    """
    commands = bot.tree.get_commands()
    embed = discord.Embed(
        title="Commandes disponibles",
        description="Voici la liste des commandes disponibles :",
        color=0xCC0000
    )

    for command in commands:
        embed.add_field(
            name=f"/{command.name}",
            value=command.description or "Pas de description disponible.",
            inline=False
        )

    await interaction.response.send_message(embed=embed, ephemeral=True)
