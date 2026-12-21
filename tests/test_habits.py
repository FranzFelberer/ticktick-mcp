"""Tests for habit support (Open API V1 /habit endpoints)."""

from unittest import mock
from unittest.mock import AsyncMock, patch

import pytest

HABIT_ID = "0123456789abcdef01234567"
OTHER_ID = "fedcba9876543210fedcba98"


def _habit(**overrides):
    habit = {
        "id": HABIT_ID,
        "name": "Lesen",
        "status": 0,
        "type": "Boolean",
        "goal": 1.0,
        "step": 1.0,
        "unit": "Count",
        "repeatRule": "RRULE:FREQ=DAILY;INTERVAL=1",
        "reminders": ["08:00"],
        "totalCheckIns": 3,
    }
    habit.update(overrides)
    return habit


# ========== Client ==========


class TestHabitClient:
    """AsyncTickTickClient habit methods call the right endpoints."""

    @pytest.fixture
    def client_and_request(self):
        from ticktick_mcp_py.client import AsyncTickTickClient

        with patch.object(
            AsyncTickTickClient, "_request", new_callable=AsyncMock
        ) as mock_request:
            yield AsyncTickTickClient(access_token="test_token"), mock_request

    @pytest.mark.asyncio
    async def test_list_habits(self, client_and_request):
        client, req = client_and_request
        req.return_value = [_habit()]
        assert await client.list_habits() == [_habit()]
        req.assert_called_once_with("GET", "/habit")

    @pytest.mark.asyncio
    async def test_get_habit(self, client_and_request):
        client, req = client_and_request
        await client.get_habit(HABIT_ID)
        req.assert_called_once_with("GET", f"/habit/{HABIT_ID}")

    @pytest.mark.asyncio
    async def test_create_habit(self, client_and_request):
        client, req = client_and_request
        data = {"name": "Lesen", "type": "Boolean"}
        await client.create_habit(data)
        req.assert_called_once_with("POST", "/habit", json=data)

    @pytest.mark.asyncio
    async def test_update_habit(self, client_and_request):
        client, req = client_and_request
        await client.update_habit(HABIT_ID, {"status": 1})
        req.assert_called_once_with("POST", f"/habit/{HABIT_ID}", json={"status": 1})

    @pytest.mark.asyncio
    async def test_checkin_habit_default_value(self, client_and_request):
        client, req = client_and_request
        await client.checkin_habit(HABIT_ID, 20261220)
        req.assert_called_once_with(
            "POST",
            f"/habit/{HABIT_ID}/checkin",
            json={"stamp": 20261220, "value": 1.0},
        )

    @pytest.mark.asyncio
    async def test_checkin_habit_with_goal(self, client_and_request):
        client, req = client_and_request
        await client.checkin_habit(HABIT_ID, 20261220, value=5.0, goal=10.0)
        req.assert_called_once_with(
            "POST",
            f"/habit/{HABIT_ID}/checkin",
            json={"stamp": 20261220, "value": 5.0, "goal": 10.0},
        )

    @pytest.mark.asyncio
    async def test_get_habit_checkins_makes_end_inclusive(self, client_and_request):
        """The API's "to" is exclusive; the client adds one day."""
        client, req = client_and_request
        req.return_value = []
        await client.get_habit_checkins([HABIT_ID, OTHER_ID], 20261225, 20261231)
        req.assert_called_once_with(
            "GET",
            "/habit/checkins",
            params={
                "habitIds": f"{HABIT_ID},{OTHER_ID}",
                "from": 20261225,
                "to": 20270101,
            },
        )

    @pytest.mark.asyncio
    async def test_request_passes_query_params(self):
        """_request forwards params to httpx."""
        from ticktick_mcp_py.client import AsyncTickTickClient

        client = AsyncTickTickClient(access_token="test_token")
        http = AsyncMock()
        response = mock.MagicMock()
        response.text = "[]"
        response.json.return_value = []
        http.request.return_value = response
        with patch.object(client, "_get_http_client", AsyncMock(return_value=http)):
            await client._request("GET", "/habit/checkins", params={"from": 1})
        http.request.assert_called_once_with(
            "GET", "/habit/checkins", json=None, params={"from": 1}
        )


# ========== Utils ==========


class TestStampHelpers:
    def test_date_to_stamp(self):
        from ticktick_mcp_py.utils import date_to_stamp

        assert date_to_stamp("2026-04-07") == 20260407

    def test_date_to_stamp_defaults_to_today(self):
        from datetime import date
        from ticktick_mcp_py.utils import date_to_stamp

        assert date_to_stamp() == int(date.today().strftime("%Y%m%d"))

    def test_date_to_stamp_rejects_bad_input(self):
        from ticktick_mcp_py.utils import date_to_stamp

        with pytest.raises(ValueError):
            date_to_stamp("07.04.2026")

    def test_stamp_to_date(self):
        from ticktick_mcp_py.utils import stamp_to_date

        assert stamp_to_date(20260407) == "2026-04-07"


# ========== Server tools ==========


@pytest.fixture
def mock_client():
    with mock.patch(
        "ticktick_mcp_py.server.get_client", new_callable=AsyncMock
    ) as mock_get_client:
        client = AsyncMock()
        mock_get_client.return_value = client
        client.list_habits.return_value = [
            _habit(),
            _habit(
                id=OTHER_ID,
                name="Wasser trinken",
                type="Real",
                goal=8.0,
                unit="Glass",
                reminders=[],
            ),
        ]
        client.create_habit.return_value = _habit(id="new1", name="Spazieren")
        client.update_habit.return_value = _habit()
        client.checkin_habit.return_value = {}
        client.get_habit_checkins.return_value = []
        yield client


class TestListHabits:
    @pytest.mark.asyncio
    async def test_lists_all_habits(self, mock_client):
        from ticktick_mcp_py.server import list_habits

        result = await list_habits()
        assert "Lesen" in result and HABIT_ID in result
        assert "Wasser trinken" in result and "goal 8.0 Glass" in result
        assert "reminders 08:00" in result

    @pytest.mark.asyncio
    async def test_empty(self, mock_client):
        from ticktick_mcp_py.server import list_habits

        mock_client.list_habits.return_value = []
        assert "No habits" in await list_habits()


class TestResolveHabit:
    @pytest.mark.asyncio
    async def test_by_id_exact_and_partial_name(self, mock_client):
        from ticktick_mcp_py.server import _resolve_habit

        assert (await _resolve_habit(mock_client, HABIT_ID))["name"] == "Lesen"
        assert (await _resolve_habit(mock_client, "lesen"))["id"] == HABIT_ID
        assert (await _resolve_habit(mock_client, "wasser"))["id"] == OTHER_ID

    @pytest.mark.asyncio
    async def test_ambiguous(self, mock_client):
        from ticktick_mcp_py.server import _resolve_habit

        with pytest.raises(LookupError, match="ambiguous"):
            await _resolve_habit(mock_client, "e")

    @pytest.mark.asyncio
    async def test_not_found_lists_active(self, mock_client):
        from ticktick_mcp_py.server import _resolve_habit

        with pytest.raises(LookupError, match="not found.*Lesen"):
            await _resolve_habit(mock_client, "Joggen")

    @pytest.mark.asyncio
    async def test_archived_habit_by_id(self, mock_client):
        """Archived habits are not listed but can be fetched by ID."""
        from ticktick_mcp_py.server import _resolve_habit

        archived_id = "aaaaaaaaaaaaaaaaaaaaaaaa"
        mock_client.get_habit.return_value = _habit(id=archived_id, status=1)
        h = await _resolve_habit(mock_client, archived_id)
        assert h["status"] == 1
        mock_client.get_habit.assert_called_once_with(archived_id)


class TestGetHabit:
    @pytest.mark.asyncio
    async def test_details(self, mock_client):
        from ticktick_mcp_py.server import get_habit

        result = await get_habit("Lesen")
        assert "Status: active" in result
        assert "Reminders: 08:00" in result
        assert "Total check-ins: 3" in result

    @pytest.mark.asyncio
    async def test_not_found(self, mock_client):
        from ticktick_mcp_py.server import get_habit

        assert "not found" in await get_habit("Joggen")


class TestCreateHabit:
    @pytest.mark.asyncio
    async def test_defaults(self, mock_client):
        from ticktick_mcp_py.server import create_habit

        result = await create_habit(name="Spazieren", reminders=["07:30"])
        assert "Habit created" in result and "new1" in result
        data = mock_client.create_habit.call_args[0][0]
        assert data == {
            "name": "Spazieren",
            "type": "Boolean",
            "goal": 1.0,
            "step": 1.0,
            "unit": "Count",
            "repeatRule": "RRULE:FREQ=DAILY;INTERVAL=1",
            "reminders": ["07:30"],
        }

    @pytest.mark.asyncio
    async def test_real_type_with_color_and_encouragement(self, mock_client):
        from ticktick_mcp_py.server import create_habit

        await create_habit(
            name="Spazieren",
            habit_type="Real",
            goal=30,
            unit="Minute",
            color="#4D8CF5",
            encouragement="Weiter so",
        )
        data = mock_client.create_habit.call_args[0][0]
        assert data["type"] == "Real" and data["goal"] == 30
        assert data["color"] == "#4D8CF5"
        assert data["encouragement"] == "Weiter so"

    @pytest.mark.asyncio
    async def test_duplicate_name_returns_existing(self, mock_client):
        from ticktick_mcp_py.server import create_habit

        result = await create_habit(name="lesen")
        assert "already exists" in result
        mock_client.create_habit.assert_not_called()

    @pytest.mark.asyncio
    async def test_invalid_type(self, mock_client):
        from ticktick_mcp_py.server import create_habit

        assert "Invalid habit_type" in await create_habit(name="X", habit_type="Number")
        mock_client.create_habit.assert_not_called()

    @pytest.mark.asyncio
    async def test_invalid_reminder(self, mock_client):
        from ticktick_mcp_py.server import create_habit

        assert "Invalid reminder" in await create_habit(name="X", reminders=["8:00"])
        mock_client.create_habit.assert_not_called()


class TestUpdateHabit:
    @pytest.mark.asyncio
    async def test_sends_only_given_fields(self, mock_client):
        from ticktick_mcp_py.server import update_habit

        result = await update_habit("Lesen", reminders=["09:15"], goal=2)
        assert "Habit updated" in result
        mock_client.update_habit.assert_called_once_with(
            HABIT_ID, {"reminders": ["09:15"], "goal": 2}
        )

    @pytest.mark.asyncio
    async def test_empty_reminders_clears(self, mock_client):
        from ticktick_mcp_py.server import update_habit

        await update_habit("Lesen", reminders=[])
        mock_client.update_habit.assert_called_once_with(HABIT_ID, {"reminders": []})

    @pytest.mark.asyncio
    async def test_nothing_to_update(self, mock_client):
        from ticktick_mcp_py.server import update_habit

        assert "Nothing to update" in await update_habit("Lesen")
        mock_client.update_habit.assert_not_called()

    @pytest.mark.asyncio
    async def test_invalid_reminder(self, mock_client):
        from ticktick_mcp_py.server import update_habit

        assert "Invalid reminder" in await update_habit("Lesen", reminders=["24:00"])
        mock_client.update_habit.assert_not_called()


class TestArchiveHabit:
    @pytest.mark.asyncio
    async def test_archive(self, mock_client):
        from ticktick_mcp_py.server import archive_habit

        result = await archive_habit("Lesen")
        assert "archived" in result
        mock_client.update_habit.assert_called_once_with(HABIT_ID, {"status": 1})

    @pytest.mark.asyncio
    async def test_restore(self, mock_client):
        from ticktick_mcp_py.server import archive_habit

        result = await archive_habit("Lesen", archived=False)
        assert "restored" in result
        mock_client.update_habit.assert_called_once_with(HABIT_ID, {"status": 0})


class TestCheckinHabit:
    @pytest.mark.asyncio
    async def test_defaults_to_goal_and_today(self, mock_client):
        from ticktick_mcp_py.server import checkin_habit
        from ticktick_mcp_py.utils import date_to_stamp

        result = await checkin_habit("Lesen")
        assert "Checked in: Lesen" in result
        mock_client.checkin_habit.assert_called_once_with(
            HABIT_ID, date_to_stamp(), value=1.0, goal=1.0
        )

    @pytest.mark.asyncio
    async def test_real_habit_with_value_and_date(self, mock_client):
        from ticktick_mcp_py.server import checkin_habit

        result = await checkin_habit("Wasser", date="2026-04-07", value=5)
        assert "2026-04-07" in result and "5/8 Glass" in result
        mock_client.checkin_habit.assert_called_once_with(
            OTHER_ID, 20260407, value=5, goal=8.0
        )

    @pytest.mark.asyncio
    async def test_invalid_date(self, mock_client):
        from ticktick_mcp_py.server import checkin_habit

        assert "Invalid date" in await checkin_habit("Lesen", date="gestern")
        mock_client.checkin_habit.assert_not_called()


class TestGetHabitCheckins:
    @pytest.mark.asyncio
    async def test_all_habits_default_range(self, mock_client):
        from datetime import date, timedelta
        from ticktick_mcp_py.server import get_habit_checkins

        today = date.today()
        mock_client.get_habit_checkins.return_value = [
            {
                "habitId": HABIT_ID,
                "checkins": [{"stamp": int(today.strftime("%Y%m%d")), "value": 1.0, "goal": 1.0}],
            }
        ]
        result = await get_habit_checkins()
        start = today - timedelta(days=6)
        mock_client.get_habit_checkins.assert_called_once_with(
            [HABIT_ID, OTHER_ID],
            int(start.strftime("%Y%m%d")),
            int(today.strftime("%Y%m%d")),
        )
        assert f"- Lesen: {today.isoformat()} (1/1)" in result
        assert "- Wasser trinken: none" in result

    @pytest.mark.asyncio
    async def test_selected_habits_and_range(self, mock_client):
        from ticktick_mcp_py.server import get_habit_checkins

        await get_habit_checkins(["Wasser"], from_date="2026-04-01", to_date="2026-04-07")
        mock_client.get_habit_checkins.assert_called_once_with(
            [OTHER_ID], 20260401, 20260407
        )

    @pytest.mark.asyncio
    async def test_from_after_to(self, mock_client):
        from ticktick_mcp_py.server import get_habit_checkins

        result = await get_habit_checkins(from_date="2026-04-08", to_date="2026-04-07")
        assert "must not be after" in result
