"""Offline contract and fan-out ingress checks; no sockets are opened."""

from types import SimpleNamespace

from common.protocol import build_downlink_packet
from scripts.check_real_network_contract import check_contract
from scripts.pc104_udp_fanout import classify_source, should_forward_downlink


def _args():
    return SimpleNamespace(
        ros_source_port=52365,
        console_source_port=52366,
        remote_console_host="192.168.0.10",
        allow_ros_downlink=True,
        allow_console_downlink=True,
        allow_nonzero_actuator=False,
        main_motor_rpm_scale=15.0,
    )


def test_repository_real_network_contract() -> None:
    assert check_contract() == []


def test_remote_console_is_accepted_only_on_its_dedicated_ingress() -> None:
    args = _args()
    assert classify_source(("192.168.0.10", 52366), args, ingress="remote") == "pyside6"
    assert classify_source(("192.168.0.10", 52366), args, ingress="local").startswith("unknown")
    assert classify_source(("192.168.0.12", 52366), args, ingress="remote").startswith("unknown")
    assert classify_source(("192.168.0.10", 52365), args, ingress="remote").startswith("unknown")
    assert classify_source(("127.0.0.1", 52365), args, ingress="local") == "ros2"


def test_remote_console_still_passes_zero_actuator_gate() -> None:
    args = _args()
    zero = dict(right=0, top=0, left=0, bottom=0, thrust=0)
    allowed, _ = should_forward_downlink(build_downlink_packet(zero), "pyside6", args)
    assert allowed
    nonzero = dict(zero, thrust=10)
    allowed, reason = should_forward_downlink(build_downlink_packet(nonzero), "pyside6", args)
    assert not allowed
    assert "non-zero actuator blocked" in reason
