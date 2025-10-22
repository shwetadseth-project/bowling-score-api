from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Union, Dict
from app.bowling import BowlingGame

app = FastAPI(title="Bowling Scoring API")

# In-memory user games
games: Dict[str, BowlingGame] = {}

class GameInput(BaseModel):
    user_id: str
    rolls: List[Union[int, str]]

@app.post("/score")
async def calculate_score(data: GameInput):
    """
    Accepts a list of rolls for a user and returns their frame scores.
    Example:
    {
      "user_id": "alice",
      "rolls": [4, 5, "X", 8, 1]
    }
    """
    # Create or update the user’s game
    if data.user_id not in games:
        games[data.user_id] = BowlingGame()

    # Replace rolls with the new sequence
    games[data.user_id].rolls = data.rolls

    # Compute frame scores
    scores = games[data.user_id].score()

    return {
        "user_id": data.user_id,
        "rolls": data.rolls,
        "frame_scores": scores
    }


@app.get("/scores")
async def get_all_scores():
    """
    Returns the scores for all users currently stored in memory.

    Example response:
    {
      "alice": [9, 19, 9],
      "bob": [15, 7]
    }
    """
    if not games:
        raise HTTPException(status_code=404, detail="No games found")

    results = {}
    for user_id, game in games.items():
        results[user_id] = game.score()

    return results