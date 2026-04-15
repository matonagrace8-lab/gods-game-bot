import os

from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters

from config import TOKEN, ADMIN_IDS
from db import init_db, get_player
from turns import is_turn_active, get_active_player_id
from handlers.player import register as register_player_handlers
from handlers.gm import register as register_gm_handlers


async def silence_guard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user:
        return

    text = update.message.text or ""
    if text.startswith("/"):
        return

    user_id = update.effective_user.id
    player = get_player(user_id)

    if not is_turn_active():
        return

    if user_id in ADMIN_IDS:
        return

    if player and player["role"] == "anomaly":
        return

    active_id = get_active_player_id()
    if active_id != user_id:
        await update.message.reply_text("🔕 Silence global : seul le joueur actif peut parler.")


def main():
    init_db()

    app = Application.builder().token(TOKEN).build()

    register_player_handlers(app)
    register_gm_handlers(app)

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, silence_guard))

    print("God’s Game bot lancé.")
    app.run_polling()


if __name__ == "__main__":
    main()