from core.bot import bot
from modules.boosters import check_message_activity, reset_booster_task, reset_reset_tracker_task
from modules.pokedex import backup_pokedex
from modules.trades import reset_trades_tracker_task, verifier_trades


@bot.event
async def on_ready():
    reset_trades_tracker_task.start()
    reset_booster_task.start()
    check_message_activity.start()
    verifier_trades.start()
    reset_reset_tracker_task.start()
    backup_pokedex.start()
    log_trade = bot.get_channel(1337837502483927191)
    log_boosters = bot.get_channel(1337838902991650947)
    log_activity = bot.get_channel(1337839147611717674)
    logs_admins = bot.get_channel(1337840211647926282)
    logs_reset = bot.get_channel(1337840460265295924)
    backup_deck = bot.get_channel(1337839228662321205)
    print(f"Connecté en tant que {bot.user}")
