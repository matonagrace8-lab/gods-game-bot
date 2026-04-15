import random
from typing import Dict, Tuple

from db import update_player


def xp_needed(level: int) -> int:
    return 100 + (level - 1) * 50


def grade_from_level(level: int) -> str:
    if level < 5:
        return "bronze"
    if level < 10:
        return "argent"
    if level < 15:
        return "or"
    if level < 20:
        return "platine"
    if level < 25:
        return "diamant"
    return "mythique"


def add_xp(player: Dict, amount: int) -> Tuple[int, int]:
    xp = player["xp"] + amount
    level = player["level"]
    skill_points = player["skill_points"]

    while xp >= xp_needed(level):
        xp -= xp_needed(level)
        level += 1
        skill_points += 3

    update_player(
        player["user_id"],
        xp=xp,
        level=level,
        skill_points=skill_points,
        grade=grade_from_level(level)
    )

    return level, xp


def compute_damage(attacker: Dict, defender: Dict) -> int:
    base = attacker["attack"] + (attacker["level"] * 2)
    defense = defender["defense"] + (defender["agility"] // 2)
    variance = random.randint(-2, 4)

    damage = base - defense + variance

    if attacker["awakened"]:
        damage += 5

    if attacker["power_name"]:
        damage += 3

    return max(1, damage)


def apply_attack(attacker: Dict, defender: Dict) -> Tuple[int, int]:
    damage = compute_damage(attacker, defender)
    new_hp = max(0, defender["hp"] - damage)
    update_player(defender["user_id"], hp=new_hp, alive=1 if new_hp > 0 else 0)

    if new_hp == 0:
        add_xp(attacker, 50)

    return damage, new_hp


def awaken_player(player: Dict):
    update_player(player["user_id"], awakened=1, max_hp=player["max_hp"] + 25, hp=player["hp"] + 25)


def format_player_stats(player: Dict) -> str:
    return (
        f"👤 {player['name']}\n"
        f"🎚 Niveau : {player['level']}\n"
        f"⭐ XP : {player['xp']}\n"
        f"🏅 Grade : {player['grade']}\n"
        f"❤️ HP : {player['hp']}/{player['max_hp']}\n"
        f"⚔️ Attaque : {player['attack']}\n"
        f"🛡 Défense : {player['defense']}\n"
        f"💨 Agilité : {player['agility']}\n"
        f"🧠 Intelligence : {player['intelligence']}\n"
        f"👁 Instinct : {player['instinct']}\n"
        f"✨ Pouvoir : {player['power_name'] or 'Aucun'}\n"
        f"🔓 Éveillé : {'Oui' if player['awakened'] else 'Non'}\n"
        f"☠️ En vie : {'Oui' if player['alive'] else 'Non'}"
    )