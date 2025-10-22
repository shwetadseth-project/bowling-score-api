from typing import  Union, Optional


class BowlingGame:
    """
    Object-oriented bowling score calculator.

    Supports:
      Strikes ("X")
      Spares ("/")
      Open frames (normal rolls)
      10th-frame bonus logic
      Partial games (returns None for incomplete frames)

    The rolls list is flat, e.g.:
        ["X", 7, "/", 9, 0, 8, "/", "X", "X", 9, 0, 7, 3, 4, 4, "X"]

    Each element is one roll in order of play.
    """

    def __init__(self):
        self.rolls: list[Union[int, str]] = []

    # -------------------------------------------------------------------------
    # RECORDING ROLLS
    # -------------------------------------------------------------------------
    def roll(self, pins: Union[int, str]):
        """Add a roll to the game. Can be a number (0-9), '/', or 'X'."""
        self.rolls.append(pins)

    # -------------------------------------------------------------------------
    # ROLL VALUE CONVERSION
    # -------------------------------------------------------------------------
    def roll_value(self, rolls: list[Union[int, str]], i: int) -> int:
        """
        Converts symbols ('X', '/') to their numeric value.

        Examples:
            rolls = [7, "/"]
            - roll_value(rolls, 0) → 7
            - roll_value(rolls, 1) → 3   # because 10 - 7 = 3

            rolls = ["X", 3]
            - roll_value(rolls, 0) → 10
        """
        r = rolls[i]

        if r == "X":  # Strike = 10 pins
            return 10

        elif r == "/":  # Spare = enough pins to make total 10 in the frame
            # Example:
            #   rolls = [7, "/"]
            #   previous roll = 7 (at i-1)
            #   '/' means: "knock down the rest to reach 10"
            #   → 10 - 7 = 3
            return 10 - self.roll_value(rolls, i - 1)

        else:
            # Normal numeric roll (0–9)
            return int(r)

    # -------------------------------------------------------------------------
    # FRAME DETECTION HELPERS
    # -------------------------------------------------------------------------
    def _is_strike(self, rolls: list[Union[int, str]], i: int) -> bool:
        """Check if this roll is a strike."""
        return rolls[i] == "X"

    def _is_spare(self, rolls: list[Union[int, str]], i: int) -> bool:
        """Check if this frame is a spare (second roll is '/')."""
        return i + 1 < len(rolls) and rolls[i + 1] == "/"
 
    # -------------------------------------------------------------------------
    # FRAME SCORERS
    # -------------------------------------------------------------------------
    def _score_strike(self, rolls: list[Union[int, str]], i: int) -> Optional[int]:
        """
        Score a strike.

        Strike rule → 10 + next two rolls.

        Example:
            rolls = ["X", 7, 2]
            Frame score = 10 + 7 + 2 = 19
        """
        if i + 2 < len(rolls):  # Need at least two more rolls after this strike
            return 10 + self.roll_value(rolls, i + 1) + self.roll_value(rolls, i + 2)
        return None  # Not enough rolls yet to calculate bonus

    def _score_spare(self, rolls: list[Union[int, str]], i: int) -> Optional[int]:
        """
        Score a spare.

        Spare rule → 10 + pins from *next roll*.

        Example:
            rolls = [7, "/", 5]
            Frame score = 10 + 5 = 15

        Why i+2?
            Because:
                i     = first roll (7)
                i+1   = '/'  → same frame
                i+2   = next roll (5) → bonus roll after the spare
        """
        if i + 2 < len(rolls):  # Need the next roll after spare
            return 10 + self.roll_value(rolls, i + 2)
        return None  # Not enough rolls yet to compute bonus

    def _score_open_frame(self, rolls: list[Union[int, str]], i: int) -> int:
        """
        Score a regular open frame (no strike/spare).

        Example:
            rolls = [4, 5]
            Frame score = 4 + 5 = 9
        """
        return self.roll_value(rolls, i) + self.roll_value(rolls, i + 1)

    # -------------------------------------------------------------------------
    # 10th FRAME SPECIAL HANDLING
    # -------------------------------------------------------------------------
    def _score_tenth_frame(self, rolls: list[Union[int, str]]) -> Optional[int]:
        """
        The 10th frame can have up to 3 rolls.

        - If strike → add next two rolls
        - If spare → add next one roll
        - Else → just sum the two rolls

        Examples:
            ["X", 7, 2] → 10 + 7 + 2 = 19
            [7, "/", 5] → 10 + 5 = 15
            [8, 1]      → 8 + 1 = 9
        """
        if len(rolls) < 2:
            return None

        if rolls[0] == "X":  # Strike
            if len(rolls) >= 3:
                return 10 + self.roll_value(rolls, 1) + self.roll_value(rolls, 2)
            return None

        if rolls[1] == "/":  # Spare
            if len(rolls) >= 3:
                return 10 + self.roll_value(rolls, 2)
            return None

        # Open frame
        return self.roll_value(rolls, 0) + self.roll_value(rolls, 1)

    # -------------------------------------------------------------------------
    # MAIN SCORING LOOP
    # -------------------------------------------------------------------------
    def score(self) -> list[Optional[int]]:
        """
        Return a list of per-frame scores (not cumulative).

        Handles strikes, spares, and 10th-frame bonuses.
        Returns None for incomplete frames.

        Example:
            rolls = [4, 5, "X", 8, 1]
            Output = [9, 19, 9]
        """
        scores: list[Optional[int]] = []
        rolls = self.rolls
        i = 0  # pointer to current roll index

        for frame in range(10):
            if i >= len(rolls):
                break  # Game not long enough yet

            # --- 10th FRAME ---
            if frame == 9:
                tenth_score = self._score_tenth_frame(rolls[i:])
                scores.append(tenth_score)
                break

            # --- STRIKE ---
            if self._is_strike(rolls, i):
                scores.append(self._score_strike(rolls, i))
                i += 1  # Strike uses one roll
                continue

            # --- SPARE ---
            if self._is_spare(rolls, i):
                scores.append(self._score_spare(rolls, i))
                i += 2  # Spare uses two rolls
                continue

            # --- OPEN FRAME ---
            if i + 1 < len(rolls):
                scores.append(self._score_open_frame(rolls, i))
                i += 2
            else:
                scores.append(None)
                break

        return scores
