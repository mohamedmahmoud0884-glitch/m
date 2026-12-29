"""Check YouTube links and refresh stored video titles from YouTube oEmbed."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import quote, parse_qs, urlparse
from urllib.request import Request, urlopen
import json
import re

ROOT = Path(__file__).resolve().parent
FILES = sorted((ROOT / "content").glob("chapter*.json"))


def get_video_id(url):
    parsed = urlparse(url)
    query_id = parse_qs(parsed.query).get("v", [None])[0]
    return query_id or parsed.path.strip("/").split("/")[0]


def fetch(video_id):
    watch = f"https://www.youtube.com/watch?v={video_id}"
    endpoint = "https://www.youtube.com/oembed?url=" + quote(watch, safe="") + "&format=json"
    request = Request(endpoint, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=25) as response:
        data = json.load(response)
    return video_id, data["title"]


chapters = [(path, json.loads(path.read_text(encoding="utf-8"))) for path in FILES]
all_videos = [video for _, chapter in chapters for topic in chapter["topics"] for video in topic["videos"]]
ids = sorted({get_video_id(video["url"]) for video in all_videos})
checked = {}
errors = []
with ThreadPoolExecutor(max_workers=6) as pool:
    futures = {pool.submit(fetch, video_id): video_id for video_id in ids}
    for future in as_completed(futures):
        video_id = futures[future]
        try:
            checked[video_id] = future.result()[1]
        except Exception as exc:
            errors.append((video_id, str(exc)))

for path, chapter in chapters:
    changed = False
    for topic in chapter["topics"]:
        for video in topic["videos"]:
            identifier = get_video_id(video["url"])
            if identifier in checked and video["title"] != checked[identifier]:
                video["title"] = checked[identifier]
                changed = True
    if changed:
        path.write_text(json.dumps(chapter, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print(f"YouTube oEmbed: {len(checked)}/{len(ids)} video IDs verified")
print(f"Canonical content titles refreshed: {sum(1 for _ in checked)} metadata results")
for video_id, error in errors:
    print(f"FAILED {video_id}: {error}")
if errors:
    raise SystemExit(1)
