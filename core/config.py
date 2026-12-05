import os

from dotenv import load_dotenv

load_dotenv()


TOKEN = os.getenv("DISCORD_TOKEN")

LISTE_CARTES_FILE = "liste_cartes.json"
POKEDEX_FILE = "pokedex.json"
BOOSTER_STATE_FILE = "booster_state.json"
MESSAGES_FILE = "messages.json"
BONUS_TRACKER_FILE = "bonus_tracker.json"
TRADES_FILE = "trades.json"

RARETES = {
    "Common": 65.8,
    "Uncommon": 28.0,
    "Rare": 10.0,
    "Epic": 5.0,
    "Legendary": 1.0,
    "Ultra": 0.1
}

log_trade = 1337837502483927191
log_boosters = 1337838902991650947
log_activity = 1337839147611717674
logs_admins = 1337840211647926282
logs_reset = 1337840460265295924
backup_deck = 1337839228662321205

ROLE_ID = 1337818353846194227
OWNER_ID = 781524251332182016

RARETES_POSSIBLES = ["Common", "Uncommon", "Rare", "Epic", "Legendary", "Ultra", "Tout"]
