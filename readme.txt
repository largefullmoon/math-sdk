Casino Slot Game - Complete Backend Implementation
==================================================

This is a complete casino slot game backend built with the math-sdk from stake.com.

GAME MECHANICS
==============

1. BONUS ROUNDS
   - Cost: 100x base spin amount
   - Triggers: Number of free spins = 2 * number of scatter symbols (minimum 4)
     * 2 scatters = 4 free spins
     * 3 scatters = 6 free spins
     * 4 scatters = 8 free spins
     * ... up to 10 scatters = 20 free spins
   - Retriggers: 3 or more scatter symbols during a bonus round award additional free spins
     * 3 scatters = +1 free spin
     * 4 scatters = +2 free spins
     * ... up to 10 scatters = +8 free spins
   - Wild multipliers more likely to land during bonus rounds
   - Larger wilds are possible
   - Since we include a tumble mechanic, it is possible a 7th scatter could fall onto the board

2. MULTIPLIERS
   - Multipliers are their own symbols ("M") with a random multiplier value assigned to them
   - They are NOT wilds and do NOT count towards any symbol combinations
   - Multiplier symbols are assigned a random value from a list of values and probabilities:
     * Base game: 2x-20x multipliers
     * Free spins: 2x-100x multipliers
   - Multipliers only apply during free spins (bonus rounds)
   - All multiplier values on the board are summed and applied to the tumble win

3. BUFFED SPINS
   - Cost: 2x base spin amount
   - Doubles the likelihood of landing a bonus round
   - Defined in its own reel (BUFF.csv)
   - Uses separate reel configuration with increased scatter probability

4. SCATTER PAY
   - Symbols pay out if there are at least 8 of the same symbol on the board
   - Works with the tumble mechanic - symbols are removed after winning
   - See get_scatterpays_update_wins() in game_executables.py

5. TUMBLE MECHANIC
   - When enough symbols are present for a win, those symbols are removed from the board
   - Symbols from above shift down to fill in the space
   - This can create cascading wins
   - See run_spin() in gamestate.py

REEL FILES
==========

- BR0.csv: Base game reel
- FR0.csv: Free game reel (with more wilds and multipliers)
- BUFF.csv: Buffed spin reel (with doubled scatter likelihood)
- WCAP.csv: Win cap reel (for optimization, with high-value symbols)

REEL GENERATION
===============

Reels are generated with proper scatter symbol spacing:
- Scatter symbols have a minimum distance in each reel
- If there's a scatter symbol at index 100 in reel #1, and the slot game has 5 rows of symbols,
  then the closest second scatter symbol can be at index 94 or 106 (minimum distance of 5)

To regenerate reels, run:
    python generate_reels.py

OPTIMIZATION
=============

The game includes optimization setup for:
- Base mode: Standard RTP optimization
- Bonus mode: Bonus round RTP optimization
- Buffed mode: Buffed spin RTP optimization

Run optimization with:
    python run.py

FILES
=====

- game_config.py: Game configuration with all mechanics, bet modes, and distributions
- gamestate.py: Main game state with spin execution and tumble mechanics
- game_executables.py: Game-specific executable functions (scatter pay, multipliers, bonus triggers)
- game_calculations.py: Multiplier calculations
- game_override.py: Special symbol assignments (multiplier values)
- game_events.py: Custom events for multiplier information
- game_optimization.py: RTP optimization parameters
- run.py: Main script for generating table files and running simulations
