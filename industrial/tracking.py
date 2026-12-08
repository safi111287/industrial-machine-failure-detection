import json
from datetime import datetime, timezone


def record(path, entry):
    with path.open("a", encoding="utf-8") as file:
        file.write(
            json.dumps({"utc": datetime.now(timezone.utc).isoformat(), **entry}) + "\n"
        )
