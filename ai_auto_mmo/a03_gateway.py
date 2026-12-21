"""Mock-only integration boundary. No provider calls."""
from a03_budget import reserve

def authorize_paid(db, task, estimated_max_vnd, paid_enabled=False):
    return reserve(db, task["attempt_id"], task["store_id"], estimated_max_vnd, paid_enabled)

def mock_node(state):
    return {"gateway_result": {"store_id": state["store_id"], "status": "mock", "cost_vnd": 0}}

def mock_request(task):
    return mock_node(task)["gateway_result"]
