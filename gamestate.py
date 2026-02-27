"""Gamestate for casino slot game with tumble mechanics, bonus rounds, and scatter pay."""

from game_override import GameStateOverride
from src.calculations.scatter import Scatter

# Safety cap to prevent infinite tumble loops (e.g. in buffed mode with favorable RNG).
MAX_TUMBLE_ITERATIONS = 200


class GameState(GameStateOverride):
    """Gamestate for a single spin"""

    def run_spin(self, sim: int, simulation_seed=None):
        """Main spin execution with tumble mechanics."""
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            self.draw_board()

            self.get_scatterpays_update_wins()
            self.emit_tumble_win_events()  # Transmit win information

            # Tumble mechanic: remove winning symbols and let symbols fall
            tumble_count = 0
            while (
                self.win_data["totalWin"] > 0
                and not self.wincap_triggered
                and tumble_count < MAX_TUMBLE_ITERATIONS
            ):
                self.tumble_game_board()
                self.get_scatterpays_update_wins()
                self.emit_tumble_win_events()  # Transmit win information
                tumble_count += 1

            self.set_end_tumble_event()
            self.win_manager.update_gametype_wins(self.gametype)

            # Check for bonus round trigger
            if self.check_fs_condition() and self.check_freespin_entry():
                self.run_freespin_from_base()

            self.evaluate_finalwin()
            self.check_repeat()

        self.imprint_wins()

    def run_freespin(self):
        """Execute free spins with tumble mechanics, retriggers, and multipliers."""
        self.reset_fs_spin()
        while self.fs < self.tot_fs:
            # Resets global multiplier at each spin
            self.update_freespin()
            self.draw_board()

            self.get_scatterpays_update_wins()
            self.emit_tumble_win_events()  # Transmit win information

            # Tumble mechanic during free spins
            tumble_count = 0
            while (
                self.win_data["totalWin"] > 0
                and not self.wincap_triggered
                and tumble_count < MAX_TUMBLE_ITERATIONS
            ):
                self.tumble_game_board()
                self.update_global_mult()  # Special mechanic - increase multiplier with every tumble
                self.get_scatterpays_update_wins()
                self.emit_tumble_win_events()  # Transmit win information
                tumble_count += 1

            self.set_end_tumble_event()
            self.win_manager.update_gametype_wins(self.gametype)

            # Check for retrigger (3+ scatters during bonus round)
            if self.check_fs_condition():
                self.update_fs_retrigger_amt()

        self.end_freespin()
