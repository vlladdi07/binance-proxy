"""
Binance Proxy Server для Render.com
Обходить гео-блокування Binance через US сервер
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import urllib.request
import urllib.parse
import json
import os

app = FastAPI()

@app.get("/")
def root():
    return {"status": "ok", "service": "binance-proxy"}

@app.get("/proxy")
def proxy(url: str, request: Request):
    """
    Приймає ?url=https://fapi.binance.com/...
    Пробрасує всі заголовки (включаючи X-MBX-APIKEY)
    Повертає відповідь від Binance
    """
    try:
        # Беремо всі заголовки з оригінального запиту
        headers = {}
        for key, value in request.headers.items():
            if key.lower() not in ("host", "content-length"):
                headers[key] = value

        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = resp.read()
            return JSONResponse(content=json.loads(data))

    except urllib.error.HTTPError as e:
        error_body = e.read()
        try:
            return JSONResponse(
                status_code=e.code,
                content=json.loads(error_body)
            )
        except Exception:
            return JSONResponse(
                status_code=e.code,
                content={"error": str(e)}
            )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
