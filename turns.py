import random
import time
from typing import List, Optional, Dict

TURN_STATE = {
    "active": False,
    "order": [],
    "index": -1,
    "active_player_id": None,
    "started_at": None,
}


def start_turn(order: List[int]) -> int:
    random.shuffle(order)
    TURN_STATE["active"] = True
    TURN_STATE["order"] = order
    TURN_STATE["index"] = 0
    TURN_STATE["active_player_id"] = order[0] if order else None
    TURN_STATE["started_at"] = time.time()
    return TURN_STATE["active_player_id"]


def next_turn() -> Optional[int]:
    if not TURN_STATE["active"]:
        return None

    TURN_STATE["index"] += 1

    if TURN_STATE["index"] >= len(TURN_STATE["order"]):
        end_turn()
        return None

    TURN_STATE["active_player_id"] = TURN_STATE["order"][TURN_STATE["index"]]
    TURN_STATE["started_at"] = time.time()
    return TURN_STATE["active_player_id"]


def end_turn():
    TURN_STATE["active"] = False
    TURN_STATE["order"] = []
    TURN_STATE["index"] = -1
    TURN_STATE["active_player_id"] = None
    TURN_STATE["started_at"] = None


def is_turn_active() -> bool:
    return TURN_STATE["active"]


def get_active_player_id() -> Optional[int]:
    return TURN_STATE["active_player_id"]


def get_elapsed_seconds() -> int:
    if not TURN_STATE["started_at"]:
        return 0
    return int(time.time() - TURN_STATE["started_at"])