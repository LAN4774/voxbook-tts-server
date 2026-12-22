from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, JSONResponse
import edge_tts

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def speed_to_rate(speed: float) -> str:
    pct = round((float(speed) - 1.0) * 100)
    return f"+{pct}%" if pct >= 0 else f"{pct}%"

@app.get("/")
async def root():
    return {"status": "VoxBook Edge TTS OK"}

@app.post("/")
async def tts(request: Request):
    body = await request.json()
    text = (body.get("input") or body.get("text") or "").strip()
    voice = body.get("voice") or "ru-RU-DmitryNeural"
    speed = body.get("speed") or 1.0

    if not text:
        return JSONResponse({"error": "Empty text"}, status_code=400)

    rate = speed_to_rate(speed)
    communicate = edge_tts.Communicate(text[:2000], voice, rate=rate)
    audio_bytes = bytearray()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_bytes.extend(chunk["data"])

    return Response(content=bytes(audio_bytes), media_type="audio/mpeg")
