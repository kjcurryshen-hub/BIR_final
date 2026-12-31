# Run the local BIR app with py app.py.

import argparse
import json
import logging
import mimetypes
import os
import socket
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit

import places
import vision
from catalog import (PAGE_ASSETS, WEB, load_catalog, load_side_dishes, photo_file, photo_paths, render_chat_page,
                     render_page, render_places_page, set_main_photo)
from encoders import MODELS

MAX_REQUEST = 3 * 1024 * 1024


def search_inputs(data):
    if not isinstance(data, dict):
        raise ValueError("搜尋資料格式錯誤。")
    mode = data.get("mode")
    target = data.get("target", "recipe")
    query = data.get("query", "")
    photo = data.get("photo")
    if mode not in ("text", "image", "hybrid") or target not in ("recipe", "photo"):
        raise ValueError("請選擇有效的搜尋方式。")
    if not isinstance(query, str) or len(query) > 400:
        raise ValueError("文字查詢上限為 400 字。")
    query = query.strip()
    if mode != "image" and not query:
        raise ValueError("請輸入料理名稱、食材或描述。")
    if mode != "text" and not isinstance(photo, str):
        raise ValueError("請先上傳一張料理照片。")
    return mode, target, query, photo


def chat_inputs(data):
    # POST /api/chat: {"message": str, "photo": data URL (optional), "context": dict from the previous answer}.
    if not isinstance(data, dict):
        raise ValueError("聊天資料格式錯誤。")
    message = data.get("message") or ""
    photo = data.get("photo")
    context = data.get("context")
    context = {} if context is None else context
    if not isinstance(message, str) or len(message) > 400:
        raise ValueError("訊息上限為 400 字。")
    if photo is not None and not isinstance(photo, str):
        raise ValueError("照片資料格式錯誤。")
    if not isinstance(context, dict):
        raise ValueError("對話資料格式錯誤。")
    message = message.strip()
    if not message and not photo:
        raise ValueError("請輸入問題，或附上一張料理照片。")
    return message, photo, context


def chat_answer(index, recipes, message, photo, context, sides=(), plates=None, gemini=None):
    # sides: the foods of a bento (catalog.load_side_dishes). plates: plates.PlateReader, or None to treat every photo as
    # one dish. Its model is loaded at the first bento photo: without a network (the first time) the photo is one dish.
    # gemini: vision.GeminiReader, or None without a key. It looks at every photo first.
    import chat

    def search(query, conditions):
        return index.search("text", "recipe", query, None, conditions=conditions)["results"]

    def read_plate(photo, recognition):
        if recognition is not None and not plates.several(recognition):
            return None
        try:
            return plates.read(photo)
        except OSError:
            logging.exception("無法載入切開照片的模型")
            return {"items": [], "regions": 0, "failed": True}

    def look(photo, message):
        try:
            return gemini.read(photo, message)
        except vision.VisionError as error:
            return {"failed": str(error)}

    return chat.respond(message, photo, context, recipes, search, index.recognize,
                        sides, read_plate if plates else None, look if gemini else None)


def load_plates(plates):
    # In the background after the start: the first time the model that cuts photos (156 MB) is downloaded.
    try:
        plates.load()
    except Exception as error:   # the site works without it, and the next bento photo tries again
        logging.warning("切開便當照片的模型還沒載入，附上便當照片時會再試一次：%s", error)


class RecipeServer(ThreadingHTTPServer):
    # A browser asks for all files of a page at once; with the usual queue of 5 some of them are refused on a busy computer.
    request_queue_size = 100
    # On Windows a second server would share the port without a word, and the browser may still get the old one.
    allow_reuse_address = os.name != "nt"


class RecipeHandler(BaseHTTPRequestHandler):
    def respond(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def respond_json(self, status, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.respond(status, data, "application/json; charset=utf-8")

    def do_GET(self):
        # Photo file names can be Chinese (data/external/...): compare the decoded path.
        path = unquote(urlsplit(self.path).path)
        if path in ("/", "/index.html"):
            self.respond(HTTPStatus.OK, self.server.page, "text/html; charset=utf-8")
        elif path in ("/chat", "/chat.html"):
            self.respond(HTTPStatus.OK, self.server.chat_page, "text/html; charset=utf-8")
        elif path in ("/places", "/places.html"):
            self.respond(HTTPStatus.OK, self.server.places_page, "text/html; charset=utf-8")
        elif path in self.server.assets:
            file = self.server.assets[path]
            content_type = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
            self.respond(HTTPStatus.OK, file.read_bytes(), content_type)
        elif path == "/favicon.ico":
            self.respond(HTTPStatus.NO_CONTENT, b"", "image/x-icon")
        else:
            self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self):
        route = urlsplit(self.path).path
        # Looking for shops needs no model, so it also works with --preview.
        if route not in ("/api/search", "/api/chat", "/api/places") or (route != "/api/places" and self.server.index is None):
            self.respond_json(HTTPStatus.NOT_FOUND, {"error": "目前使用互動預覽模式。"})
            return
        if self.headers.get_content_type() != "application/json":
            self.respond_json(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, {"error": "搜尋資料需使用 JSON。"})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size < 1 or size > MAX_REQUEST:
                self.respond_json(HTTPStatus.BAD_REQUEST, {"error": "搜尋資料大小超過可處理的範圍。"})
                return
            data = json.loads(self.rfile.read(size))
        except (UnicodeDecodeError, ValueError):
            self.respond_json(HTTPStatus.BAD_REQUEST, {"error": "搜尋資料格式錯誤。"})
            return

        try:
            if route == "/api/chat":
                result = chat_answer(self.server.index, self.server.recipes, *chat_inputs(data),
                                     getattr(self.server, "sides", ()), getattr(self.server, "plates", None),
                                     getattr(self.server, "gemini", None))
            elif route == "/api/places":
                result = places.search(data, self.server.recipes, places.api_key())
            else:
                result = self.server.index.search(*search_inputs(data))
        except ValueError as error:
            self.respond_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
            return
        except RuntimeError:
            logging.exception("CLIP 搜尋失敗")
            self.respond_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": "模型暫時無法完成搜尋，請再試一次。"})
            return
        self.respond_json(HTTPStatus.OK, result)


def lan_address():
    # Address of this computer on the local network, or None without a network. Connecting a UDP socket sends nothing: it
    # only makes the system choose the network card.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            probe.connect(("192.0.2.1", 9))
            return probe.getsockname()[0]
        except OSError:
            return None


def main():
    parser = argparse.ArgumentParser(description="台灣小吃圖鑑")
    parser.add_argument("--preview", action="store_true", help="用瀏覽器端的輕量比對預覽介面")
    parser.add_argument("--device", choices=("cpu", "cuda"), help="指定 CLIP 執行裝置")
    parser.add_argument("--model", choices=MODELS, help="使用的模型（預設讀 config.json 的 model）")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--lan", action="store_true", help="同一個 Wi-Fi 的手機也能開（預設只有這台電腦能開）")
    args = parser.parse_args()

    # Before the models: whoever starts the site twice hears it at once.
    try:
        server = RecipeServer(("0.0.0.0" if args.lan else "127.0.0.1", args.port), RecipeHandler)
    except OSError:
        parser.exit(1, f"埠號 {args.port} 已經有程式在用，可能是網站已經開著。請先關掉原本的視窗（或在裡面按 Ctrl+C），"
                       f"或改用另一個埠號：py app.py --port {args.port + 1}\n")

    catalog = load_catalog()
    # Photo URLs as the page writes them; dataset photos are read from data/external/.
    assets = {f"/{path}": photo_file(path) for path in photo_paths(catalog)}
    for styles, scripts in PAGE_ASSETS.values():
        assets.update({f"/{name}": WEB / name for name in [*styles, *scripts]})

    index = None
    if not args.preview:
        try:
            from retrieval import ClipIndex
        except ModuleNotFoundError as error:
            parser.exit(1, f"缺少模型相依套件（{error.name}），請先執行 py -m pip install -r requirements.txt。\n")
        try:
            index = ClipIndex(catalog["recipes"], device=args.device, model=args.model)
        except ModuleNotFoundError as error:
            parser.exit(1, f"缺少模型需要的套件（{error.name}），請先執行 py -m pip install -r requirements.txt。\n")
        similar = index.similar_dishes()
        typical = index.typical_photos()
        for recipe in catalog["recipes"]:
            recipe["similar"] = similar[recipe["id"]]
            # Dishes that only have dataset photos show their most typical photo first.
            set_main_photo(recipe, typical.get(recipe["id"], 0))

    engine = "preview" if args.preview else "clip"
    with server:
        server.assets = assets
        server.index = index
        server.page = render_page(catalog, engine).encode("utf-8")
        gemini_key = vision.api_key() if index is not None else ""
        server.chat_page = render_chat_page(catalog, engine, bool(gemini_key)).encode("utf-8")
        google = bool(places.api_key())
        server.places_page = render_places_page(catalog, engine, google).encode("utf-8")
        server.recipes = catalog["recipes"]
        side_dishes = load_side_dishes(catalog["recipes"])
        server.sides = side_dishes["sides"]
        server.gemini = vision.GeminiReader(catalog["recipes"], server.sides, gemini_key) if gemini_key else None
        if index is not None:
            from plates import PlateReader
            server.plates = PlateReader(index, side_dishes)
            threading.Thread(target=load_plates, args=(server.plates,), daemon=True).start()
        print(f"台灣小吃圖鑑已啟動，請開啟 http://127.0.0.1:{server.server_port}", flush=True)
        if args.lan:
            address = lan_address()
            print(f"手機請連同一個 Wi-Fi，開啟 http://{address}:{server.server_port}" if address
                  else "找不到區域網路位址，請確認電腦已連上 Wi-Fi。", flush=True)
        print("找店家頁：" + ("使用 Google 地圖評分" if google else f"沒有設定 {places.KEY_NAME}，使用觀光署開放資料"), flush=True)
        if index is not None:
            print("算這一餐的照片：" + (f"傳給 Gemini（{server.gemini.model}）辨識" if gemini_key
                                 else f"沒有設定 {vision.KEY_NAME}，用這台電腦上的模型辨識"), flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
