# Run the local BIR app with py app.py.

import argparse
import json
import logging
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit

import places
from catalog import (PAGE_ASSETS, WEB, load_catalog, photo_file, photo_paths, render_chat_page, render_page,
                     render_places_page, set_main_photo)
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


def chat_answer(index, recipes, message, photo, context):
    import chat

    def search(query, conditions):
        return index.search("text", "recipe", query, None, conditions=conditions)["results"]

    return chat.respond(message, photo, context, recipes, search, index.recognize)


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
                result = chat_answer(self.server.index, self.server.recipes, *chat_inputs(data))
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


def main():
    parser = argparse.ArgumentParser(description="台灣小吃圖鑑")
    parser.add_argument("--preview", action="store_true", help="用瀏覽器端的輕量比對預覽介面")
    parser.add_argument("--device", choices=("cpu", "cuda"), help="指定 CLIP 執行裝置")
    parser.add_argument("--model", choices=MODELS, help="使用的模型（預設讀 config.json 的 model）")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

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
    with ThreadingHTTPServer(("127.0.0.1", args.port), RecipeHandler) as server:
        server.assets = assets
        server.index = index
        server.page = render_page(catalog, engine).encode("utf-8")
        server.chat_page = render_chat_page(catalog, engine).encode("utf-8")
        google = bool(places.api_key())
        server.places_page = render_places_page(catalog, engine, google).encode("utf-8")
        server.recipes = catalog["recipes"]
        print(f"台灣小吃圖鑑已啟動，請開啟 http://127.0.0.1:{server.server_port}", flush=True)
        print("找店家頁：" + ("使用 Google 地圖評分" if google else f"沒有設定 {places.KEY_NAME}，使用觀光署開放資料"), flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
