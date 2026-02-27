"""Casino slot game calculations"""

from src.executables.executables import Executables


class GameCalculations(Executables):
    """Game specific calculations for Casino Slot game."""

    def get_board_multipliers(self, multiplier_key: str = "multiplier") -> tuple:
        """Find multiplier symbols from board and return a safe board multiplier.

        Notes:
            - To prevent RTP blow-ups, we use the maximum multiplier found on the board (not the sum).
            - We also cap the multiplier to a reasonable upper bound.

        Returns:
            tuple: (board_mult, mult_info) where board_mult is the applied multiplier,
                   and mult_info is a list of dicts with reel, row, and value for each multiplier.
        """
        max_cap = getattr(self.config, "max_board_multiplier", 20)

        board_mult = 1
        mult_info = []
        for reel, _ in enumerate(self.board):
            for row, _ in enumerate(self.board[reel]):
                if self.board[reel][row].check_attribute(multiplier_key):
                    mult_value = int(self.board[reel][row].get_attribute(multiplier_key))
                    board_mult = max(board_mult, mult_value)
                    mult_info.append({"reel": reel, "row": row, "value": mult_value})

        board_mult = max(1, min(int(board_mult), int(max_cap)))
        return board_mult, mult_info
