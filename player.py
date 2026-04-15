from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from db import get_player, upsert_player, list_players
from game import format_player_stats
from turns import is_turn_active, get_active_player_id, next_turn


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    upsert_player(user.id, user.first_name)
    await update.message.reply_text(
        f"⚡ {user.first_name} entre dans God’s Game.\n"
        f"Utilise /stats pour voir ton profil."
    )


async def join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    upsert_player(user.id, user.first_name)
    await update.message.reply_text(f"✅ {user.first_name} rejoint le jeu.")


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    player = get_player(user.id)

    if not player:
        await update.message.reply_text("Tu n'es pas encore enregistré. Utilise /start.")
        return

    await update.message.reply_text(format_player_stats(player))


async def power(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    player = get_player(user.id)

    if not player:
        await update.message.reply_text("Tu n'es pas encore enregistré.")
        return

    if not player["power_name"]:
        await update.message.reply_text("Tu n'as pas encore de pouvoir.")
        return

    msg = (
        f"✨ Pouvoir : {player['power_name']}\n"
        f"📜 Description : {player['power_desc'] or 'Aucune'}\n"
        f"🔐 Condition : {player['power_condition'] or 'Aucune'}"
    )
    await update.message.reply_text(msg)


async def attack(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from db import update_player
    from game import apply_attack

    user = update.effective_user
    attacker = get_player(user.id)

    if not attacker:
        await update.message.reply_text("Tu n'es pas enregistré.")
        return

    if not is_turn_active():
        await update.message.reply_text("Aucun tour en cours.")
        return

    if get_active_player_id() != user.id and attacker["role"] != "anomaly":
        await update.message.reply_text("🔕 Silence global : ce n’est pas ton tour.")
        return

    if not context.args:
        await update.message.reply_text("Utilise : /attack ID_DU_JOUEUR")
        return

    try:
        target_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("ID invalide.")
        return

    defender = get_player(target_id)
    if not defender:
        await update.message.reply_text("Cible introuvable.")
        return

    if defender["alive"] == 0:
        await update.message.reply_text("Cette cible est déjà hors jeu.")
        return

    damage, new_hp = apply_attack(attacker, defender)

    await update.message.reply_text(
        f"⚔️ {attacker['name']} attaque {defender['name']} et inflige {damage} dégâts.\n"
        f"❤️ HP restant de la cible : {new_hp}"
    )

    next_turn()


async def endturn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_turn_active():
        await update.message.reply_text("Aucun tour actif.")
        return

    await update.message.reply_text("⏭️ Tour terminé.")
    next_turn()


def register(app: Application):
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("join", join))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("power", power))
    app.add_handler(CommandHandler("attack", attack))
    app.add_handler(CommandHandler("endturn", endturn))