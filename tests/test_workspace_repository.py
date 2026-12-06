from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest

from datapulse.db import workspace_repository


@pytest.fixture
def mock_workspace_connection():
    with patch(
        "datapulse.db.workspace_repository.get_db_connection"
    ) as mock_get_connection:
        connection = MagicMock()
        cursor = MagicMock()

        connection.cursor.return_value.__enter__.return_value = cursor
        mock_get_connection.return_value = connection

        yield connection, cursor


def test_first_user_becomes_initial_workspace_owner(
    mock_workspace_connection,
):
    connection, cursor = mock_workspace_connection

    user_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()

    cursor.fetchone.side_effect = [
        {"workspace_id": workspace_id},
        None,
        {
            "membership_id": membership_id,
            "workspace_id": workspace_id,
            "user_id": user_id,
            "role": "OWNER",
            "joined_at": None,
        },
    ]

    result = workspace_repository.assign_workspace_for_new_user(
        user_id,
        "Ayush Acharya",
    )

    assert result["workspace_id"] == workspace_id
    assert result["user_id"] == user_id
    assert result["role"] == "OWNER"
    assert result["workspace_name"] == "DataPulse Workspace"
    assert result["is_initial_workspace"] is True

    queries = [call.args[0] for call in cursor.execute.call_args_list]

    assert "FOR UPDATE" in queries[0]
    assert "INSERT INTO workspaces" not in "\n".join(queries)

    connection.commit.assert_called_once()
    connection.close.assert_called_once()


def test_subsequent_user_receives_separate_workspace(
    mock_workspace_connection,
):
    connection, cursor = mock_workspace_connection

    user_id = uuid4()
    initial_workspace_id = uuid4()
    personal_workspace_id = uuid4()
    membership_id = uuid4()

    cursor.fetchone.side_effect = [
        {"workspace_id": initial_workspace_id},
        {"membership_id": uuid4()},
        {
            "workspace_id": personal_workspace_id,
            "name": "Ayush Acharya's Workspace",
            "is_initial_workspace": False,
        },
        {
            "membership_id": membership_id,
            "workspace_id": personal_workspace_id,
            "user_id": user_id,
            "role": "OWNER",
            "joined_at": None,
        },
    ]

    result = workspace_repository.assign_workspace_for_new_user(
        user_id,
        "Ayush Acharya",
    )

    assert result["workspace_id"] == personal_workspace_id
    assert result["workspace_id"] != initial_workspace_id
    assert result["role"] == "OWNER"
    assert result["is_initial_workspace"] is False

    connection.commit.assert_called_once()
    connection.close.assert_called_once()


def test_workspace_assignment_rolls_back_on_failure(
    mock_workspace_connection,
):
    connection, cursor = mock_workspace_connection

    cursor.fetchone.return_value = None

    with pytest.raises(
        RuntimeError,
        match="Initial DataPulse workspace was not found",
    ):
        workspace_repository.assign_workspace_for_new_user(
            uuid4(),
            "Ayush Acharya",
        )

    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()
    connection.close.assert_called_once()


def test_workspace_assignment_rejects_empty_name(
    mock_workspace_connection,
):
    connection, _ = mock_workspace_connection

    with pytest.raises(ValueError, match="Full name is required"):
        workspace_repository.assign_workspace_for_new_user(
            uuid4(),
            " ",
        )

    connection.close.assert_not_called()


def test_workspace_assignment_rejects_invalid_user_uuid():
    with pytest.raises(ValueError):
        workspace_repository.assign_workspace_for_new_user(
            "invalid-uuid",
            "Ayush Acharya",
        )


def test_get_user_workspaces(mock_workspace_connection):
    connection, cursor = mock_workspace_connection

    user_id = uuid4()
    expected_workspaces = [
        {
            "workspace_id": uuid4(),
            "name": "DataPulse Workspace",
            "role": "OWNER",
        }
    ]

    cursor.fetchall.return_value = expected_workspaces

    result = workspace_repository.get_user_workspaces(user_id)

    assert result == expected_workspaces

    query, params = cursor.execute.call_args.args

    assert "workspace_memberships" in query
    assert "INNER JOIN workspaces" in query
    assert params == (user_id,)

    connection.close.assert_called_once()


def test_get_user_workspaces_returns_empty_list(
    mock_workspace_connection,
):
    connection, cursor = mock_workspace_connection
    cursor.fetchall.return_value = []

    result = workspace_repository.get_user_workspaces(uuid4())

    assert result == []
    connection.close.assert_called_once()


def test_get_workspace_membership(mock_workspace_connection):
    connection, cursor = mock_workspace_connection

    user_id = uuid4()
    workspace_id = uuid4()

    expected_membership = {
        "membership_id": uuid4(),
        "user_id": user_id,
        "workspace_id": workspace_id,
        "role": "OWNER",
    }

    cursor.fetchone.return_value = expected_membership

    result = workspace_repository.get_workspace_membership(
        user_id,
        workspace_id,
    )

    assert result == expected_membership

    query, params = cursor.execute.call_args.args

    assert "workspace_memberships" in query
    assert params == (user_id, workspace_id)

    connection.close.assert_called_once()


def test_get_workspace_membership_not_found(
    mock_workspace_connection,
):
    connection, cursor = mock_workspace_connection
    cursor.fetchone.return_value = None

    result = workspace_repository.get_workspace_membership(
        uuid4(),
        uuid4(),
    )

    assert result is None
    connection.close.assert_called_once()


def test_get_workspace_membership_rejects_invalid_uuid():
    with pytest.raises(ValueError):
        workspace_repository.get_workspace_membership(
            "invalid-user-id",
            uuid4(),
        )
