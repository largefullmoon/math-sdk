"""Custom events for casino slot game.

Event types and payloads are consumed by the scatter web SDK (bookEventHandlerMap).
boardMultiplierInfo: multInfo.positions (reel, row, multiplier), winInfo (tumbleWin, boardMult, totalWin) in cents.
"""

BOARD_MULT_INFO = "boardMultiplierInfo"


def send_mult_info_event(gamestate, board_mult: int, mult_info: list, base_win: float, updated_win: float):
    """Emit boardMultiplierInfo event for frontend (tumble win × board mult = total, positions 1-based when padded)."""
    multiplier_info = {"positions": []}
    row_offset = 1 if gamestate.config.include_padding else 0
    for m in range(len(mult_info)):
        multiplier_info["positions"].append({
            "reel": mult_info[m]["reel"],
            "row": mult_info[m]["row"] + row_offset,
            "multiplier": mult_info[m]["value"],
        })

    win_info = {
        "tumbleWin": int(round(min(base_win, gamestate.config.wincap) * 100)),
        "boardMult": board_mult,
        "totalWin": int(round(min(updated_win, gamestate.config.wincap) * 100)),
    }

    assert abs(updated_win - base_win * board_mult) < 0.2, "boardMult application mismatch"
    event = {
        "index": len(gamestate.book.events),
        "type": BOARD_MULT_INFO,
        "multInfo": multiplier_info,
        "winInfo": win_info,
    }
    gamestate.book.add_event(event)
