"""Config file parser module."""
from typing import Any


def parse_config(path: str) -> dict[str, Any]:
    """Parse maze configuration file."""
    config: dict[str, Any] = {}

    try:
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except FileNotFoundError:
        raise FileNotFoundError(f"Config file not found: {path}")

    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ValueError(f"Invalid line: {line}")
        key, value = line.split("=", 1)
        config[key.strip()] = _convert_value(key.strip(), value.strip())

    mandatory = ["WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"]
    for k in mandatory:
        if k not in config:
            raise ValueError(f"Missing mandatory key: {k}")

    w: int = config["WIDTH"]
    h: int = config["HEIGHT"]
    ex, ey = config["ENTRY"]
    exx, exy = config["EXIT"]

    if not (0 <= ex < w and 0 <= ey < h):
        raise ValueError(f"ENTRY ({ex},{ey}) out of bounds")
    if not (0 <= exx < w and 0 <= exy < h):
        raise ValueError(f"EXIT ({exx},{exy}) out of bounds")
    if config["ENTRY"] == config["EXIT"]:
        raise ValueError("ENTRY and EXIT must be different")

    return config


def _convert_value(key: str, value: str) -> Any:
    """Convert string values into correct types."""
    if key in ("WIDTH", "HEIGHT"):
        try:
            val = int(value)
        except ValueError:
            raise ValueError(f"Invalid integer for {key}: {value}")
        if val <= 0:
            raise ValueError(f"{key} must be > 0")
        return val

    if key in ("ENTRY", "EXIT"):
        try:
            x, y = value.split(",")
            return (int(x.strip()), int(y.strip()))
        except Exception:
            raise ValueError(f"Invalid coordinate for {key}: {value}")

    if key == "PERFECT":
        return value.lower() == "true"

    if key == "SEED":
        try:
            return int(value)
        except ValueError:
            raise ValueError(f"SEED must be an integer: {value}")

    if key == "OUTPUT_FILE":
        if not value:
            raise ValueError("OUTPUT_FILE cannot be empty")
        return value

    return value
