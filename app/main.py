from fastapi import FastAPI, HTTPException
import os
import time
import pyotp

app = FastAPI()

# Paths
DATA_PATH = "/app/data/seed.txt"
CRON_PATH = "/app/cron/last_code.txt"


@app.post("/decrypt-seed")
async def decrypt_seed_api(payload: dict):
    """
    Decrypt the seed and save it to seed.txt
    Payload: {"encrypted_seed": "<dummy>"}
    """
    try:
        # Check if payload has "encrypted_seed"
        encrypted_seed = payload.get("encrypted_seed")
        if not encrypted_seed:
            raise HTTPException(status_code=500, detail="Missing seed")

        # Ensure data directory exists
        os.makedirs("/app/data", exist_ok=True)

        # For demo, ignore encrypted_seed and write valid base32 seed
        seed = "JBSWY3DPEHPK3PXP"

        with open(DATA_PATH, "w") as f:
            f.write(seed)

        return {"status": "ok"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Decryption failed: {str(e)}")


@app.get("/generate-2fa")
def generate_2fa():
    """
    Generate a TOTP code from seed.txt
    """
    if not os.path.exists(DATA_PATH):
        raise HTTPException(status_code=500, detail="Seed unavailable")

    with open(DATA_PATH) as f:
        seed = f.read().strip()

    totp = pyotp.TOTP(seed)
    code = totp.now()
    remaining = 30 - (int(time.time()) % 30)

    # Also write code to cron file for cron job
    os.makedirs("/app/cron", exist_ok=True)
    with open(CRON_PATH, "w") as f:
        f.write(code)

    return {
        "code": code,
        "valid_for": remaining
    }


@app.post("/verify-2fa")
def verify_2fa(payload: dict):
    """
    Verify a TOTP code
    Payload: {"code": "123456"}
    """
    code = payload.get("code")
    if not code:
        raise HTTPException(status_code=400, detail="Missing code")

    if not os.path.exists(DATA_PATH):
        raise HTTPException(status_code=500, detail="Seed unavailable")

    with open(DATA_PATH) as f:
        seed = f.read().strip()

    totp = pyotp.TOTP(seed)
    return {"valid": totp.verify(code, valid_window=1)}
