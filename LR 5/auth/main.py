import logging
from fastapi import FastAPI, Header, HTTPException, Response

logging.basicConfig(level=logging.INFO, format="%(asctime)s | auth | %(message)s")
log = logging.getLogger("auth")

app = FastAPI(title="Auth Service")

VALID_KEYS = {
    "fan-key": "fan_01",
    "vip-key": "analyst_vip",
}


@app.api_route("/verify", methods=["GET", "POST", "HEAD"])
def verify(response: Response, x_api_key: str = Header(default=""), x_request_id: str = Header(default="-")):
    user = VALID_KEYS.get(x_api_key)
    if not user:
        log.warning("req_id=%s | доступ запрещён (ключ='%s')", x_request_id, x_api_key)
        raise HTTPException(status_code=401, detail="Invalid API Key")

    log.info("req_id=%s | доступ разрешён -> user=%s", x_request_id, user)
    response.headers["X-User"] = user
    return {"status": "ok", "user": user}


@app.get("/health")
def health():
    return {"status": "ok"}