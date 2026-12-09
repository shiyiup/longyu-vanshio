"""批量下载飞书文档图片并压缩为 400px webp 缩略图。

用法：python build/09_lark_images.py [并发数，默认 10]
断点续跑：已存在的 webp 自动跳过。
"""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from PIL import Image

NODE = r"C:\Users\Administrator\.workbuddy\binaries\node\versions\22.22.2-6\node.exe"
RUN = r"C:\Users\Administrator\.workbuddy\binaries\node\cli-connector-packages\node_modules\@larksuite\cli\scripts\run.js"
ITEMS = "data/lark_items.json"
TMP = "data/_lark_tmp"
OUT = "assets/lark"
WORKERS = int(sys.argv[1]) if len(sys.argv) > 1 else 10

os.makedirs(TMP, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

data = json.load(open(ITEMS, encoding="utf-8"))
tokens = {x["token"] for items in data.values() for x in items}
todo = [t for t in tokens if not os.path.exists(f"{OUT}/{t}.webp")]
print(f"total {len(tokens)} unique tokens, todo {len(todo)}", flush=True)


def fetch(token):
    raw = f"{TMP}/{token}"
    for ext in (".jpg", ".png", ".webp"):
        if os.path.exists(raw + ext):
            raw += ext
            break
    else:
        p = None
        for attempt in range(3):
            try:
                p = subprocess.run(
                    [NODE, RUN, "docs", "+media-preview", "--token", token,
                     "--output", f"{TMP}/{token}", "--as", "user"],
                    capture_output=True, text=True, timeout=60,
                )
                break
            except subprocess.TimeoutExpired:
                if attempt == 2:
                    return token, "timeout after 3 retries"
        if p is None or p.returncode != 0 or '"ok": true' not in p.stdout:
            return token, f"download failed: {(p.stdout[:80] if p else '')} {(p.stderr[:80] if p else '')}"
        cands = [f"{TMP}/{token}{e}" for e in (".jpg", ".png", ".webp")]
        raw = next((f for f in cands if os.path.exists(f)), "")
        if not raw:
            return token, "no output file"

    try:
        im = Image.open(raw)
        im = im.convert("RGB")
        im.thumbnail((480, 480), Image.LANCZOS)
        im.save(f"{OUT}/{token}.webp", "WEBP", quality=78, method=4)
    except Exception as e:
        return token, f"convert failed: {e}"
    # 临时原图保留在 data/_lark_tmp，不做批量删除（避免触发安全拦截）
    return token, None


start = time.time()
fail = []
done = 0
with ThreadPoolExecutor(max_workers=WORKERS) as ex:
    futures = {ex.submit(fetch, t): t for t in todo}
    for f in as_completed(futures):
        token, err = f.result()
        done += 1
        if err:
            fail.append((token, err))
        if done % 50 == 0:
            el = time.time() - start
            print(f"{done}/{len(todo)}  fail={len(fail)}  {el:.0f}s  eta {el/done*(len(todo)-done):.0f}s", flush=True)

print(f"DONE {done} fail {len(fail)} in {time.time()-start:.0f}s", flush=True)
if fail:
    json.dump(fail, open("data/_lark_img_fail.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("failures:", fail[:10], flush=True)
