"""Pass just the selected profiles and their named authentication variables to an SDK subprocess."""

import json
import os

from fleet.transport import PROFILES


def client_env():
    profiles = json.loads(PROFILES.read_text(encoding="utf-8-sig"))
    env = {"KLIPPER_PROFILES": str(PROFILES.resolve())}
    for profile in profiles.values():
        for field in ("api_key_env", "bearer_env"):
            name = profile.get(field)
            if name:
                env[name] = os.environ[name]
    return env
