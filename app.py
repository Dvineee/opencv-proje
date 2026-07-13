from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any, Dict

import cv2
import numpy as np
from fastapi import FastAPI, Request, WebSocket
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from config import load_config, save_config, add_area
from core.capture import ScreenCapture
from core.detector import TileDetector
from core.websocket import ConnectionManager

app = FastAPI(title="Rizikolu Vision V1")
static_dir = str(Path(__file__).resolve().parent / "static")
templates_dir = str(Path(__file__).resolve().parent / "templates")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

templates = Jinja2Templates(directory=templates_dir)
# Disable Jinja2 template caching to avoid unhashable globals causing cache-key errors
try:
    templates.env.cache = {}
    templates.env.cache_size = 0
except Exception:
    pass

capture = ScreenCapture()
detector = TileDetector()
manager = ConnectionManager()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
    tpl_path = Path(__file__).resolve().parent / "templates" / "index.html"
    with tpl_path.open("r", encoding="utf-8") as f:
        content = f.read()
    return HTMLResponse(content)


@app.get("/api/config")
async def get_config() -> JSONResponse:
    return JSONResponse(load_config())


@app.post("/api/config")
async def post_config(payload: Dict[str, Any]) -> JSONResponse:
    save_config(payload)
    return JSONResponse({"status": "ok"})


@app.get("/api/window")
async def get_window() -> JSONResponse:
    rect = capture.get_window_rect("101 Okey Plus")
    if rect is None:
        rect = capture.get_window_rect("101 Okey Plus | Oyna - Opera")
    return JSONResponse({"window": rect})


@app.get("/api/screenshot")
async def get_screenshot() -> Response:
    # Try both window titles
    data = capture.capture_window_bytes("101 Okey Plus")
    if data is None:
        data = capture.capture_window_bytes("101 Okey Plus | Oyna - Opera")
    if data is None:
        return JSONResponse({"error": "window_not_found"}, status_code=404)
    return Response(content=data, media_type="image/png")


@app.post("/api/areas")
async def post_area(payload: Dict[str, Any]) -> JSONResponse:
    cfg = load_config()
    area = add_area(cfg, payload.get("name", "Alan"), int(payload.get("left", 0)), int(payload.get("top", 0)), int(payload.get("width", 0)), int(payload.get("height", 0)))
    save_config(cfg)
    return JSONResponse(area)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await manager.connect(websocket)
    try:
        while True:
            await asyncio.sleep(0.1)
            frame = capture.capture_window("101 Okey Plus")
            if frame is None:
                frame = capture.capture_window("101 Okey Plus | Oyna - Opera")
            if frame is None:
                continue
            areas = load_config()["areas"]
            results = []
            for area in areas:
                if not area.get("enabled", False):
                    continue
                left = area.get("left", 0)
                top = area.get("top", 0)
                width = area.get("width", 0)
                height = area.get("height", 0)
                if width <= 0 or height <= 0:
                    continue
                roi = frame[top : top + height, left : left + width]
                result = detector.detect(roi)
                item = {"id": area["id"], "name": area["name"], **result}
                # Attach debug image if requested
                debug_enabled = area.get("debug", False) or load_config().get("debug_all", False)
                if debug_enabled and roi is not None and roi.size != 0:
                    try:
                        import base64

                        ok, buf = cv2.imencode(".jpg", roi)
                        if ok:
                            b64 = base64.b64encode(buf.tobytes()).decode("ascii")
                            item["debug_image_jpg"] = b64
                    except Exception:
                        pass
                results.append(item)
            await manager.broadcast({"type": "update", "results": results, "fps": capture.fps()})
    except Exception:
        manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
