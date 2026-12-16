"""Keep CLI credentials, prompts and diagnostics out of the MCP transport."""

import subprocess
from pathlib import Path

from pydantic import BaseModel, TypeAdapter, ValidationError

_PACKAGE = Path(__file__).resolve().parent
_CLI = _PACKAGE / "isardvdi"
if not _CLI.is_file():  # Source checkout
    _CLI = _PACKAGE.parent / "cli" / "bin" / "isardvdi"


class Desktop(BaseModel):
    id: str
    name: str
    status: str
    ip: str | None


_DESKTOPS = TypeAdapter(list[Desktop])


def desktops() -> list[Desktop]:
    try:
        result = subprocess.run(
            ["bash", str(_CLI), "list", "--cached-json"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=True,
            timeout=135,
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError("IsardVDI timed out. Try again later.") from None
    except (OSError, subprocess.CalledProcessError):
        raise RuntimeError(
            "Cannot list desktops. Check CLI dependencies and run isardvdi list in a terminal."
        ) from None

    try:
        return _DESKTOPS.validate_json(result.stdout)
    except ValidationError:
        raise RuntimeError("Invalid desktop list from IsardVDI.") from None


def find_desktop(desktop_id: str) -> Desktop:
    for desktop in desktops():
        if desktop.id == desktop_id:
            return desktop
    raise ValueError("Unknown desktop ID. Choose an ID from isard_list.")
