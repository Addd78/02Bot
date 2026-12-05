import json

import discord

from core.bot import bot


async def send_log(channel_id, message):
    channel = bot.get_channel(channel_id)
    if channel:
        await channel.send(message)

def create_small_embed(description=None, color=0x0E297B):
	embed = discord.Embed(
		description=description,
		color=color
	)
	return embed

def load_json(file):
    try:
        with open(file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_json(file, data):
    with open(file, 'w') as f:
        json.dump(data, f, indent=4)

def load_emojis(filename='emojis.json'):
    with open(filename, 'r') as file:
        return json.load(file)

emojis = load_emojis()

def get_emoji(name):
    return emojis.get(name, '')
