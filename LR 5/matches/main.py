import logging
import os
from datetime import datetime, timezone
from fastapi import FastAPI, Header, HTTPException

INSTANCE = os.getenv("INSTANCE_NAME", "matches-unknown")

logging.basicConfig(level=logging.INFO, format=f"%(asctime)s | {INSTANCE} | %(message)s")
log = logging.getLogger("matches")

app = FastAPI(title="Matches Service")

MATCHES = {
    1: {"id": 1, "home": "Arsenal", "away": "Manchester City", "score": "2:1", "minute": 78, "status": "LIVE"},
    2: {"id": 2, "home": "Liverpool", "away": "Chelsea", "score": "1:1", "minute": 64, "status": "LIVE"},
    3: {"id": 3, "home": "Tottenham", "away": "Newcastle", "score": "3:2", "minute": 90, "status": "FT"},
}

TABLE = [
    {"pos": 1, "team": "Arsenal", "played": 16, "points": 38},
    {"pos": 2, "team": "Liverpool", "played": 16, "points": 36},
    {"pos": 3, "team": "Manchester City", "played": 16, "points": 34},
    {"pos": 4, "team": "Chelsea", "played": 16, "points": 31},
    {"pos": 5, "team": "Newcastle", "played": 16, "points": 28},
]


@app.get("/matches")
def list_matches(x_request_id: str = Header(default="-"), x_user: str = Header(default="internal")):
    log.info("req_id=%s | GET /matches (user=%s)", x_request_id, x_user)
    return {
        "served_by": INSTANCE,
        "requested_by": x_user,
        "items": list(MATCHES.values()),
    }


@app.get("/matches/{match_id}")
def get_match(match_id: int, x_request_id: str = Header(default="-"), x_user: str = Header(default="internal")):
    log.info("req_id=%s | GET /matches/%s (user=%s)", x_request_id, match_id, x_user)
    if match_id not in MATCHES:
        raise HTTPException(status_code=404, detail="Матч не найден")
    return {
        **MATCHES[match_id],
        "served_by": INSTANCE,
    }


@app.get("/table")
def get_table(x_request_id: str = Header(default="-")):
    now = datetime.now(timezone.utc).strftime("%H:%M:%S UTC")
    log.info("req_id=%s | GET /table -> свежий расчёт в %s", x_request_id, now)
    return {
        "league": "Premier League",
        "served_by": INSTANCE,
        "generated_at": now,
        "standings": TABLE,
    }


@app.get("/health")
def health():
    return {"status": "ok", "instance": INSTANCE}