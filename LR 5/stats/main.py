import asyncio
import logging
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO, format="%(asctime)s | stats | %(message)s")
log = logging.getLogger("stats")

app = FastAPI(title="Stats Service")

STATE = {"slow": False, "delay_sec": 3.0}

STATS = {
    1: {
        "match_id": 1,
        "possession": {"home": "54%", "away": "46%"},
        "shots_on_target": {"home": 7, "away": 4},
        "xg": {"home": 2.15, "away": 1.08},
        "top_scorer": "Bukayo Saka (24', 67')",
    },
    2: {
        "match_id": 2,
        "possession": {"home": "58%", "away": "42%"},
        "shots_on_target": {"home": 6, "away": 5},
        "xg": {"home": 1.62, "away": 1.31},
        "top_scorer": "Florian Wirtz (41')",
    },
    3: {
        "match_id": 3,
        "possession": {"home": "51%", "away": "49%"},
        "shots_on_target": {"home": 8, "away": 6},
        "xg": {"home": 2.40, "away": 1.95},
        "top_scorer": "Sandro Tonali (52')",
    },
}


class ModePayload(BaseModel):
    slow: bool


@app.get("/admin/mode")
def get_mode():
    return STATE


@app.post("/admin/mode")
def set_mode(body: ModePayload, x_request_id: str = Header(default="-")):
    STATE["slow"] = body.slow
    log.warning("req_id=%s | режим задержки переключён -> slow=%s", x_request_id, STATE["slow"])
    return STATE


@app.get("/stats/{match_id}")
async def get_stats(match_id: int, x_request_id: str = Header(default="-")):
    log.info("req_id=%s | GET /stats/%s (slow=%s)", x_request_id, match_id, STATE["slow"])
    if STATE["slow"]:
        await asyncio.sleep(STATE["delay_sec"])

    if match_id not in STATS:
        raise HTTPException(status_code=404, detail="Статистика не найдена")
    return STATS[match_id]


@app.get("/health")
def health():
    return {"status": "ok"}