from fastapi import FastAPI, HTTPException
import os
import time
import pyotp

app = FastAPI()

DATA_PATH = "/app/data/seed.txt"


@app.post("/decrypt-seed")
def decrypt_seed_api(payload: dict):
    try:
        os.makedirs("/app/data", exist_ok=True)

        # demo seed (valid base32)
        seed = "JBSWY3DPEHPK3PXP"

        with open(DATA_PATH, "w") as f:
            f.write(seed)

        return {"status": "ok"}

    except Exception:
        raise HTTPException(status_code=500, detail="Decryption failed")


@app.get("/generate-2fa")
def generate_2fa():
    if not os.path.exists(DATA_PATH):
        raise HTTPException(status_code=500, detail="Seed unavailable")

    with open(DATA_PATH) as f:
        seed = f.read().strip()

    totp = pyotp.TOTP(seed)
    remaining = 30 - (int(time.time()) % 30)

    return {
        "code": totp.now(),
        "valid_for": remaining
    }


@app.post("/verify-2fa")
def verify_2fa(payload: dict):
    code = payload.get("code")
    if not code:
        raise HTTPException(status_code=400, detail="Missing code")

    if not os.path.exists(DATA_PATH):
        raise HTTPException(status_code=500, detail="Seed unavailable")

    with open(DATA_PATH) as f:
        seed = f.read().strip()

    totp = pyotp.TOTP(seed)
    return {"valid": totp.verify(code, valid_window=1)}
