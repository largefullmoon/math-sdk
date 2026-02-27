"""
Casino slot game executables - handles scatter pay, tumble mechanics, bonus rounds, and multipliers.
"""

from copy import copy

from game_calculations import GameCalculations
from src.calculations.scatter import Scatter
from game_events import send_mult_info_event
from src.events.events import (
    set_win_event,
    set_total_event,
    fs_trigger_event,
    update_tumble_win_event,
    update_global_mult_event,
    update_freespin_event,
)


class GameExecutables(GameCalculations):
    """Game specific executable functions. Used for grouping commonly used/repeated applications."""

    def set_end_tumble_event(self):
        """After all tumbling events have finished, multiply tumble-win by a safe board multiplier."""
        if self.gametype == self.config.freegame_type:  # Only multipliers in freegame
            board_mult, mult_info = self.get_board_multipliers()
            base_tumble_win = copy(self.win_manager.spin_win)
            self.win_manager.set_spin_win(base_tumble_win * board_mult)
            if self.win_manager.spin_win > 0 and len(mult_info) > 0:
                send_mult_info_event(
                    self,
                    board_mult,
                    mult_info,
                    base_tumble_win,
                    self.win_manager.spin_win,
                )
                update_tumble_win_event(self)

        if self.win_manager.spin_win > 0:
            set_win_event(self)
        set_total_event(self)

    def update_freespin_amount(self, scatter_key: str = "scatter"):
        """Update current and total freespin number and emit event.
        
        Base game: Number of free spins = 2 * number of scatter symbols (minimum 4)
        Free game: Retrigger - 3 or more scatters award additional free spins based on config
        """
        scatter_count = self.count_special_symbols(scatter_key)
        
        if self.gametype == self.config.basegame_type:
            # Base game trigger: Use config triggers (2 * scatter count, minimum 4)
            if scatter_count in self.config.freespin_triggers[self.config.basegame_type]:
                self.tot_fs = self.config.freespin_triggers[self.config.basegame_type][scatter_count]
            else:
                # Fallback: 2 * scatter count, minimum 4
                self.tot_fs = max(4, scatter_count * 2)
            basegame_trigger, freegame_trigger = True, False
        else:
            # Free game retrigger: 3+ scatters award additional free spins
            if scatter_count >= 3:
                if scatter_count in self.config.freespin_triggers[self.config.freegame_type]:
                    self.tot_fs += self.config.freespin_triggers[self.config.freegame_type][scatter_count]
                else:
                    # Fallback for counts > 10: continue pattern (N scatters = N - 2 additional spins)
                    self.tot_fs += scatter_count - 2
            basegame_trigger, freegame_trigger = False, True
            
        fs_trigger_event(self, basegame_trigger=basegame_trigger, freegame_trigger=freegame_trigger)

    def get_scatterpays_update_wins(self):
        """Calculate scatter pay wins (8+ of same symbol on board) and update win manager.
        
        Returns the board since we are assigning the 'explode' attribute.
        """
        self.win_data = Scatter.get_scatterpay_wins(
            self.config, self.board, global_multiplier=self.global_multiplier
        )  # Evaluate wins, self.board is modified in-place
        Scatter.record_scatter_wins(self)
        self.win_manager.tumble_win = self.win_data["totalWin"]
        self.win_manager.update_spinwin(self.win_data["totalWin"])  # Update wallet

    def update_fs_retrigger_amt(self, scatter_key: str = "scatter") -> None:
        """Update total freespin amount on retrigger.
        
        Handles cases where scatter count exceeds configured maximum (e.g., 11+ scatters
        due to tumble mechanics in buffed mode).
        
        Pattern: N scatters = (N - 2) additional free spins for retriggers.
        """
        scatter_count = self.count_special_symbols(scatter_key)
        
        # Free game retrigger: 3+ scatters award additional free spins
        if scatter_count >= 3:
            if scatter_count in self.config.freespin_triggers[self.config.freegame_type]:
                self.tot_fs += self.config.freespin_triggers[self.config.freegame_type][scatter_count]
            else:
                # Fallback for counts > 10: continue pattern (N scatters = N - 2 additional spins)
                # This matches the config pattern: 3->1, 4->2, 5->3, ..., 10->8
                self.tot_fs += scatter_count - 2
        
        fs_trigger_event(self, freegame_trigger=True, basegame_trigger=False)

    def update_freespin(self) -> None:
        """Called before a new reveal during freegame."""
        self.fs += 1
        update_freespin_event(self)
        # Reset global multiplier on each spin
        self.global_multiplier = 1
        update_global_mult_event(self)
        self.win_manager.reset_spin_win()
        self.tumblewin_mult = 0
        # Use full structure so tumble loop never sees missing keys (get_scatterpays_update_wins overwrites)
        self.win_data = {"totalWin": 0, "wins": []}
