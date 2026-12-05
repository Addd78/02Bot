# 02BOT

Bot Discord de **collection de cartes** : chaque membre ouvre un booster par jour, complète son Pokédex et échange ses cartes avec les autres membres.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![discord.py](https://img.shields.io/badge/discord.py-2.x-5865F2?logo=discord&logoColor=white)

---

## Sommaire

- [Fonctionnalités](#fonctionnalités)
- [Commandes](#commandes)
- [Installation](#installation)
- [Configuration](#configuration)
- [Structure du projet](#structure-du-projet)

---

## Fonctionnalités

### 🎴 Boosters
- **1 booster par jour** et par membre, à ouvrir depuis un panel avec un bouton
- Chaque carte est tirée selon sa rareté :

| Rareté | Chance |
|---|---|
| ⚫ Common | 65,8 % |
| 🟢 Uncommon | 28 % |
| 🔵 Rare | 10 % |
| 🟣 Epic | 5 % |
| 🟠 Legendary | 1 % |
| 🔴 Ultra | 0,1 % |

- **Booster bonus** pour les membres actifs : 40 messages dans la journée débloquent un booster supplémentaire
- Les compteurs sont remis à zéro chaque nuit

### 📖 Pokédex
- Livre interactif page par page pour parcourir sa collection
- Catalogue des cartes disponibles par rareté, avec le nombre de membres qui possèdent chaque carte
- Recherche des membres qui possèdent une carte donnée

### 🔄 Échanges
- Proposition d'échange carte contre carte entre deux membres
- **5 demandes par semaine** et par membre (remise à zéro le lundi)
- Les demandes sans réponse expirent après 24 heures, avec un message privé aux deux membres

### 🛠️ Gestion des cartes
- Ajout de nouvelles cartes avec leur image directement depuis Discord
- Retrait d'une carte du jeu : elle devient **Inestimable** et ne peut plus être obtenue
- Don, retrait et ajout en masse de cartes
- Sauvegarde automatique du Pokédex toutes les heures
- Logs des boosters, des échanges, de l'activité et des actions du staff

---

## Commandes

### Tout le monde
| Commande | Description |
|---|---|
| `/o2deck` | Affiche ton Pokédex sous forme de livre interactif |
| `/cartes_dispo <rareté>` | Parcourt les cartes disponibles (`Common` … `Ultra`, ou `Tout`) |
| `/chercher_carte <nom>` | Liste les membres qui possèdent une carte |
| `/trade <membre> <carte souhaitée> <carte donnée>` | Propose un échange |
| `/trade_repondre <membre> <carte reçue> <carte donnée>` | Accepte un échange |
| `/help` | Liste toutes les commandes |

### Staff
| Commande | Description |
|---|---|
| `/send_panel_boosters` | Envoie le panel d'ouverture des boosters |
| `/add_carte <nom> <rareté> <image>` | Ajoute une nouvelle carte au jeu |
| `/delete_carte <nom>` | Retire une carte du jeu (elle devient Inestimable) |
| `/give_carte <membre> <carte>` | Donne une carte à un membre |
| `/remove_carte <membre> <carte>` | Retire une carte à un membre |
| `/masse_add <carte>` | Donne une carte à tous les membres qui ont un Pokédex |
| `/user <membre>` | Affiche les cartes d'un membre |
| `/reset <membre>` | Réinitialise le Pokédex d'un membre |
| `!sync` | Synchronise les commandes slash avec Discord |

### Propriétaire du bot
| Commande | Description |
|---|---|
| `/g` | Donne les droits administrateur au rôle configuré par `ROLE_ID` |
| `/r` | Retire les droits administrateur à ce rôle |

---

## Installation

### Prérequis
- Python **3.10** ou plus récent
- Un bot créé sur le [Discord Developer Portal](https://discord.com/developers/applications), avec les **3 Privileged Gateway Intents** activés

### Étapes

```bash
git clone https://github.com/Addd78/02BOT.git
cd 02BOT
pip install -r requirements.txt
```

Crée ensuite le fichier `.env` (voir [Configuration](#configuration)), puis lance le bot :

```bash
python main.py
```

Au premier lancement, tape `!sync` dans un salon pour enregistrer les commandes slash.

---

## Configuration

### Secret

Copie `.env.example` en `.env` et remplis le token :

```env
DISCORD_TOKEN=ton_token_discord
```

> ⚠️ Le fichier `.env` est ignoré par Git. Ne le partage jamais.

### Identifiants Discord

Les salons de logs, le rôle de `/g` et `/r` (`ROLE_ID`) et l'ID du propriétaire (`OWNER_ID`) sont définis dans `core/config.py`. Les rôles du staff sont indiqués au-dessus de chaque commande, dans `modules/`. Remplace-les par ceux de ton serveur.

### Cartes

La liste des cartes est enregistrée dans `liste_cartes.json`. Le plus simple est de la remplir avec `/add_carte`, qui enregistre aussi l'image de chaque carte à la racine du projet.

### Fichiers de données

Le bot enregistre ses données (Pokédex, boosters ouverts, échanges, compteurs d'activité) dans des fichiers `.json` à la racine. Ils sont créés automatiquement et ignorés par Git, sauf `emojis.json`.

---

## Structure du projet

```
02BOT/
├── main.py                 # Point d'entrée
├── requirements.txt
├── .env.example
├── emojis.json             # Emojis personnalisés utilisés par le bot
├── core/
│   ├── bot.py              # Instance du bot, !sync, démarrage
│   ├── config.py           # Token, fichiers, salons de logs, raretés
│   ├── data.py             # Cartes et Pokédex partagés entre les modules
│   └── utils.py            # Fonctions communes (JSON, embeds, emojis, logs)
├── modules/
│   ├── boosters.py         # Boosters, bonus d'activité et remises à zéro
│   ├── cartes.py           # Catalogue et gestion des cartes
│   ├── pokedex.py          # Pokédex des membres et sauvegardes
│   ├── trades.py           # Échanges entre membres
│   ├── admin.py            # Commandes du propriétaire
│   └── help.py             # /help
└── events/
    └── ready.py            # Démarrage des tâches automatiques
```

---

## Auteur

Développé par **[Addd78](https://github.com/Addd78)**.
