from core.config import LISTE_CARTES_FILE, POKEDEX_FILE, TRADES_FILE
from core.utils import load_json, save_json


liste_cartes = load_json(LISTE_CARTES_FILE)
pokedex_user = load_json(POKEDEX_FILE)

trades = load_json(TRADES_FILE)

def ajouter_carte_pokedex(user_id, carte):
    user_id = str(user_id)
    if user_id not in pokedex_user:
        pokedex_user[user_id] = {}

    if carte in pokedex_user[user_id]:
        pokedex_user[user_id][carte] += 1
    else:
        pokedex_user[user_id][carte] = 1

    save_json(POKEDEX_FILE, pokedex_user)

def retirer_carte_pokedex(user_id, carte):
    user_id = str(user_id)
    if user_id in pokedex_user and carte in pokedex_user[user_id]:
        if pokedex_user[user_id][carte] > 1:
            pokedex_user[user_id][carte] -= 1
        else:
            del pokedex_user[user_id][carte]
        save_json(POKEDEX_FILE, pokedex_user)
