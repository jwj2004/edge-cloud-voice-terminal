from cloud.agent.engine import run_agent
from cloud.bus import bus


def test_turn_on_lamp():
    bus.set_device("desk-01", {"lamp": False, "ac": False})
    out = run_agent("帮我开灯", "desk-01")
    assert out["mode"] == "rule"
    assert bus.get_device("desk-01")["lamp"] is True


def test_weather():
    out = run_agent("深圳天气怎么样", "desk-01")
    assert "深圳" in out["reply"] or out["tool_results"]
