import pytest
from httpx import AsyncClient
from app.main import app


@pytest.mark.asyncio
async def test_open_frames():
    """
    Test open frame scoring (no strikes or spares).
    Example: [4, 5, 6, 3] → [9, 9]
    """
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/score", json={"user_id": "alice", "rolls": [4, 5, 6, 3]})
        data = response.json()

    assert response.status_code == 200
    assert data["frame_scores"] == [9, 9]


@pytest.mark.asyncio
async def test_spare_scoring():
    """
    Test spare logic.
    Example: [7, '/', 5, 2] → [15, 7]
    """
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/score", json={"user_id": "bob", "rolls": [7, "/", 5, 2]})
        data = response.json()

    assert response.status_code == 200
    assert data["frame_scores"] == [15, 7]


@pytest.mark.asyncio
async def test_strike_scoring():
    """
    Test strike logic.
    Example: ["X", 7, 2] → [19, 9]
    """
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/score", json={"user_id": "carol", "rolls": ["X", 7, 2]})
        data = response.json()

    assert response.status_code == 200
    assert data["frame_scores"] == [19, 9]


@pytest.mark.asyncio
async def test_perfect_game():
    """
    Test 12 strikes (perfect game).
    Expected: [30,30,30,30,30,30,30,30,30,30]
    """
    async with AsyncClient(app=app, base_url="http://test") as ac:
        rolls = ["X"] * 12
        response = await ac.post("/score", json={"user_id": "david", "rolls": rolls})
        data = response.json()

    assert response.status_code == 200
    assert data["frame_scores"] == [30] * 10


@pytest.mark.asyncio
async def test_incomplete_game():
    """
    Test partial input (in-progress game).
    Example: [4, 5, "X", 8] → [9, None, None]
    """
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/score", json={"user_id": "eve", "rolls": [4, 5, "X", 8]})
        data = response.json()

    assert response.status_code == 200
    assert data["frame_scores"] == [9, None, None]


@pytest.mark.asyncio
async def test_get_all_scores():
    """
    Test GET /scores/ returns all user scores currently in memory.

    It depends on the previous tests that have already posted scores
    for multiple users: alice, bob, carol, david, eve.
    """
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/scores")
        data = response.json()

    assert response.status_code == 200
    assert isinstance(data, dict)
    # Check that each test user appears in the results
    for user in ["alice", "bob", "carol", "david", "eve"]:
        assert user in data
        assert isinstance(data[user], list)
        # Example: each score list contains numbers or None values
        assert all(isinstance(x, (int, type(None))) for x in data[user])
