from game_executables import *
from src.events.events import update_freespin_event, update_global_mult_event
from src.calculations.statistics import get_random_outcome


class GameStateOverride(GameExecutables):
    """
    This class is used to override or extend universal state.py functions.
    e.g: A specific game may have custom book properties to reset
    """

    def reset_book(self):
        # Reset global values used across multiple projects
        super().reset_book()
        # Reset parameters relevant to local game only
        self.tumble_win = 0

    def reset_fs_spin(self):
        super().reset_fs_spin()
        self.global_multiplier = 1

    def assign_special_sym_function(self):
        """Assign special symbol functions for multiplier symbols."""
        self.special_symbol_functions = {"M": [self.assign_mult_property]}

    def assign_mult_property(self, symbol):
        """Use betmode conditions to assign multiplier attribute to multiplier symbol.
        
        Base game: 2x-20x multipliers
        Free spins: 2x-100x multipliers
        """
        multiplier_value = get_random_outcome(
            self.get_current_distribution_conditions()["mult_values"][self.gametype]
        )
        symbol.assign_attribute({"multiplier": multiplier_value})

    
    def update_global_mult(self) -> None:
        """Increase global multiplier during tumble loop with a safety cap.

        The Scatter calculation scales tumble wins using `global_multiplier`.
        Without a cap, long tumble chains can explode RTP.
        """
        cap = getattr(self.config, "max_global_multiplier", 10)
        try:
            current = int(getattr(self, "global_multiplier", 1))
            self.global_multiplier = min(int(cap), current + 1)
        except Exception:
            self.global_multiplier = 1

        update_global_mult_event(self)

def check_game_repeat(self):
        """Verify final win matches required betmode conditions."""
        if self.repeat == False:
            win_criteria = self.get_current_betmode_distributions().get_win_criteria()
            if win_criteria is not None and self.final_win != win_criteria:
                self.repeat = True
