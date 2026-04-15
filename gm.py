from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from config import ADMIN_IDS
from db import get_player, list_alive_players, list_players, update_player, upsert_player
from game import awaken_player
from turns import start_turn, next_turn, end_turn, is_turn_active, get_active_player_id


def is_admin(update: Update) -> bool:
    return update.effective_user and update.effective_user.id in ADMIN_IDS


async def gm_add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return

    if len(context.args) < 2:
        await update.message.reply_text("Utilise : /gm_add ID Nom")
        return

    try:
        user_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("ID invalide.")
        return

    name = " ".join(context.args[1:])
    upsert_player(user_id, name)
    await update.message.reply_text(f"✅ Joueur ajouté : {name} ({user_id})")


async def gm_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return

    players = list_players()
    if not players:
        await update.message.reply_text("Aucun joueur.")
        return

    lines = []
    for p in players:
        lines.append(f"{p['user_id']} | {p['name']} | L{p['level']} | HP {p['hp']} | {p['grade']}")
    await update.message.reply_text("\n".join(lines))


async def gm_turn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return

    if not context.args:
        await update.message.reply_text("Utilise : /gm_turn start | next | stop | order")
        return

    action = context.args[0].lower()

    if action == "start":
        alive = list_alive_players()
        order = [p["user_id"] for p in alive]

        if not order:
            await update.message.reply_text("Aucun joueur vivant.")
            return

        first = start_turn(order)
        name = get_player(first)["name"] if first else "personne"
        await update.message.reply_text(
            f"🎲 Tour lancé.\n"
            f"Joueur actif : {name}"
        )

    elif action == "next":
        nxt = next_turn()
        if not nxt:
            await update.message.reply_text("Le tour est terminé.")
            return
        name = get_player(nxt)["name"]
        await update.message.reply_text(f"➡️ Prochain joueur : {name}")

    elif action == "stop":
        end_turn()
        await update.message.reply_text("🛑 Tour arrêté.")

    elif action == "order":
        from turns import TURN_STATE
        if not TURN_STATE["order"]:
            await update.message.reply_text("Aucun ordre de tour.")
            return
        names = []
        for uid in TURN_STATE["order"]:
            p = get_player(uid)
            if p:
                names.append(p["name"])
        await update.message.reply_text("Ordre:\n" + "\n".join(names))

    else:
        await update.message.reply_text("Action inconnue.")


async def gm_awaken(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return

    if not context.args:
        await update.message.reply_text("Utilise : /gm_awaken ID")
        return

    try:
        user_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("ID invalide.")
        return

    player = get_player(user_id)
    if not player:
        await update.message.reply_text("Joueur introuvable.")
        return

    awaken_player(player)
    await update.message.reply_text(f"✨ {player['name']} est maintenant éveillé.")


async def gm_power(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return

    if len(context.args) < 4:
        await update.message.reply_text("Utilise : /gm_power ID Nom | Description | Condition")
        return

    try:
        user_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("ID invalide.")
        return

    rest = " ".join(context.args[1:])
    parts = [p.strip() for p in rest.split("|")]

    if len(parts) < 3:
        await update.message.reply_text("Format attendu : /gm_power ID Nom | Description | Condition")
        return

    name, desc, condition = parts[0], parts[1], parts[2]

    player = get_player(user_id)
    if not player:
        await update.message.reply_text("Joueur introuvable.")
        return

    update_player(
        user_id,
        power_name=name,
        power_desc=desc,
        power_condition=condition
    )

    await update.message.reply_text(f"✨ Pouvoir attribué à {player['name']} : {name}")


async def gm_kill(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return

    if not context.args:
        await update.message.reply_text("Utilise : /gm_kill ID")
        return

    try:
        user_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("ID invalide.")
        return

    player = get_player(user_id)
    if not player:
        await update.message.reply_text("Joueur introuvable.")
        return

    update_player(user_id, hp=0, alive=0)
    await update.message.reply_text(f"☠️ {player['name']} a été retiré du jeu.")


def register(app: Application):
    app.add_handler(CommandHandler("gm_add", gm_add))
    app.add_handler(CommandHandler("gm_list", gm_list))
    app.add_handler(CommandHandler("gm_turn", gm_turn))
    app.add_handler(CommandHandler("gm_awaken", gm_awaken))
    app.add_handler(CommandHandler("gm_power", gm_power))
    app.add_handler(CommandHandler("gm_kill", gm_kill))