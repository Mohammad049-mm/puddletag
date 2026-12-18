import os, re, sys

plugin_libs = os.path.join(os.path.dirname(__file__), "libs")
if os.path.exists(plugin_libs) and plugin_libs not in sys.path:
    sys.path.insert(0, plugin_libs)

import requests
try:
    from ytmusicapi import YTMusic
except Exception:
    YTMusic = None

ITUNES_API = "https://itunes." + "apple" + ".com/search"
DEEZER_API = "https://api.deezer." + "com/search"
LRCLIB_API = "https://lrclib." + "net/api/search"

def _tag(d, k):
    v = d.get(k, "")
    return str(v) if isinstance(v, list) and v else (str(v) if v else "")

def _clean_fn(fn):
    b = os.path.splitext(os.path.basename(fn))[0]
    b = re.sub(r"^\d+[\s._-]+", "", b)
    b = re.sub(r"[\(\[\{].*?[\)\]\}]", "", b)
    return b.replace("_", " ").replace("-", " ").strip()

def _query(primary, files=None):
    src = primary if isinstance(primary, list) and primary else files
    if src:
        f = src[0] if isinstance(src, list) else src
        if isinstance(f, dict):
            t, a, al = _tag(f, "title"), _tag(f, "artist"), _tag(f, "album")
            if t:
                return f"{t} {a}".strip()
            if a or al:
                return f"{a} {al}".strip()
            fn = _tag(f, "__filename")
            if fn:
                return _clean_fn(fn)
    return primary.strip() if isinstance(primary, str) and primary.strip() else ""

def _img(url):
    if not url:
        return None
    try:
        r = requests.get(url, timeout=10)
        if r.status_code == 200 and r.content:
            return [{"data": bytes(r.content)}]
    except Exception:
        pass
    return None

class YoutubeMusicSource:
    name = "YouTube Music"
    tooltip = "Search songs, artists, and albums on YouTube Music"
    group_by = ["album", "artist"]
    preferences = []

    def __init__(self):
        self.yt = None

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def search(self, primary, files=None):
        q = _query(primary, files)
        if not q or YTMusic is None:
            return []
        try:
            if self.yt is None:
                self.yt = YTMusic()
            items = self.yt.search(q, filter="songs", limit=15) or []
            if len(items) < 3:
                items.extend(self.yt.search(q, limit=15) or [])
        except Exception:
            return []

        res, seen, idx = [], set(), 0
        for t in items:
            if t.get("resultType") not in ("song", "video", None):
                continue
            title = str(t.get("title", ""))
            if not title:
                continue
            artist = ", ".join(a.get("name", "") for a in (t.get("artists") or []) if a.get("name"))
            al_obj = t.get("album") or {}
            album = str(al_obj.get("name", "")) if isinstance(al_obj, dict) else ""
            key = (title.lower(), artist.lower(), album.lower())
            if key in seen:
                continue
            seen.add(key)

            year = str(t.get("year", "")) if t.get("year") else ""
            thumbs = t.get("thumbnails") or []
            art = thumbs[-1].get("url", "") if thumbs else ""
            if art and "=" in art:
                art = art.split("=")[0] + "=w600-h600-l90-rj"

            ai = {"artist": artist, "album": f"{title} — {album}" if album else title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artist}
            if album:
                ti["album"] = album
            if year:
                ai["year"] = ti["year"] = year
            if idx < 3 and art:
                im = _img(art)
                if im:
                    ti["__image"] = im
            res.append((ai, [ti]))
            idx += 1
        return res

    def retrieve(self, info):
        return info, [dict(info)]

class ItunesSource:
    name = "iTunes / Apple Music"
    tooltip = "Search song metadata and cover art via iTunes"
    group_by = ["title"]
    preferences = []

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def search(self, primary, files=None):
        q = _query(primary, files)
        if not q:
            return []
        try:
            items = requests.get(ITUNES_API, params={"term": q, "entity": "song", "limit": 20}, timeout=10).json().get("results", [])
        except Exception:
            return []

        res = []
        for idx, t in enumerate(items):
            artist, album, title = str(t.get("artistName", "")), str(t.get("collectionName", "")), str(t.get("trackName", ""))
            year = str(t.get("releaseDate", ""))[:4] if t.get("releaseDate") else ""
            genre = str(t.get("primaryGenreName", ""))
            art = str(t.get("artworkUrl100", "")).replace("100x100bb", "600x600bb")
            ai = {"artist": artist, "album": f"{title} — {album}" if album else title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artist, "album": album}
            if year:
                ai["year"] = ti["year"] = year
            if genre:
                ai["genre"] = ti["genre"] = genre
            if t.get("trackNumber"):
                ti["track"] = str(t["trackNumber"])
            if idx < 3 and art:
                im = _img(art)
                if im:
                    ti["__image"] = im
            res.append((ai, [ti]))
        return res

    def retrieve(self, info):
        return info, [dict(info)]

class DeezerSource:
    name = "Deezer"
    tooltip = "Search song metadata and cover art via Deezer"
    group_by = ["title"]
    preferences = []

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def search(self, primary, files=None):
        q = _query(primary, files)
        if not q:
            return []
        try:
            items = requests.get(DEEZER_API, params={"q": q, "limit": 20}, timeout=10).json().get("data", [])
        except Exception:
            return []

        res = []
        for idx, t in enumerate(items):
            artist = str(t.get("artist", {}).get("name", ""))
            al_obj = t.get("album", {})
            album, title = str(al_obj.get("title", "")), str(t.get("title", ""))
            art = str(al_obj.get("cover_xl") or al_obj.get("cover_big") or "")
            ai = {"artist": artist, "album": f"{title} — {album}" if album else title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artist, "album": album}
            if t.get("track_position"):
                ti["track"] = str(t["track_position"])
            if idx < 3 and art:
                im = _img(art)
                if im:
                    ti["__image"] = im
            res.append((ai, [ti]))
        return res

    def retrieve(self, info):
        return info, [dict(info)]

class LrclibSource:
    name = "LRCLIB (Lyrics & Metadata)"
    tooltip = "Search song metadata and lyrics via LRCLIB"
    group_by = ["title"]
    preferences = []

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def search(self, primary, files=None):
        q = _query(primary, files)
        if not q:
            return []
        try:
            data = requests.get(LRCLIB_API, params={"q": q}, headers={"User-Agent": "puddletag-plugin/1.0"}, timeout=10).json()
        except Exception:
            return []
        if not isinstance(data, list):
            return []

        res = []
        for t in data[:15]:
            artist, album, title = str(t.get("artistName", "")), str(t.get("albumName", "")), str(t.get("trackName", ""))
            lyrics = t.get("plainLyrics") or t.get("syncedLyrics") or ""
            ai = {"artist": artist, "album": f"{title} — {album}" if album else title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artist, "album": album}
            if lyrics:
                ti["unsyncedlyrics"] = str(lyrics)
            res.append((ai, [ti]))
        return res

    def retrieve(self, info):
        return info, [dict(info)]


class SpotifySource:
    name = "Spotify"
    tooltip = "Search songs/albums on Spotify or paste a Spotify URL (no API key required)"
    group_by = ["album", "artist"]
    preferences = []

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def _fetch_embed(self, kind, item_id, load_cover=False):
        import base64 as b64, json
        embed_url = "https://open." + "spotify" + f".com/embed/{kind}/{item_id}"
        headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0",
            "Accept-Language": "en-US,en;q=0.9",
        }
        r = requests.get(embed_url, headers=headers, timeout=10)
        if r.status_code != 200:
            return None

        entity = None
        m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', r.text, re.DOTALL)
        if m:
            try:
                data = json.loads(m.group(1))
                entity = data.get("props", {}).get("pageProps", {}).get("state", {}).get("data", {}).get("entity", {})
            except Exception:
                pass

        if not entity:
            m2 = re.search(r'<script id="initial-state" type="text/plain">(.*?)</script>', r.text, re.DOTALL)
            if m2:
                try:
                    raw = b64.b64decode(m2.group(1).strip()).decode("utf-8", errors="ignore")
                    data = json.loads(raw)
                    entity = data.get("data", {}).get("entity", {})
                except Exception:
                    pass

        if not entity:
            return None

        cover_imgs = (entity.get("coverArt") or {}).get("sources") or (entity.get("visualIdentity") or {}).get("image") or []
        first_img = next(iter(cover_imgs), {}) if isinstance(cover_imgs, list) else {}
        art_url = first_img.get("url", "") if isinstance(first_img, dict) else ""
        im = _img(art_url) if (load_cover and art_url) else None

        rel_date = str((entity.get("releaseDate") or {}).get("isoString", ""))
        year = rel_date[:4] if len(rel_date) >= 4 else ""

        if kind == "track":
            title = str(entity.get("name", "") or entity.get("title", ""))
            artists = ", ".join(a.get("name", "") for a in (entity.get("artists") or []) if a.get("name")) or str(entity.get("subtitle", ""))
            if not title:
                return None
            ai = {"artist": artists, "album": title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artists}
            if year:
                ai["year"] = ti["year"] = year
            if im:
                ti["__image"] = im
            return (ai, [ti])

        if kind == "album":
            album_name = str(entity.get("name", "") or entity.get("title", ""))
            album_artists = ", ".join(a.get("name", "") for a in (entity.get("artists") or []) if a.get("name")) or str(entity.get("subtitle", ""))
            track_list = entity.get("trackList") or []
            tracks = []
            for idx, tr in enumerate(track_list, 1):
                t_title = str(tr.get("title", ""))
                t_artist = str(tr.get("subtitle", "")) or album_artists
                if not t_title:
                    continue
                ti = {"title": t_title, "artist": t_artist, "album": album_name, "track": str(idx)}
                if year:
                    ti["year"] = year
                if im:
                    ti["__image"] = im
                tracks.append(ti)
            if not tracks:
                return None
            ai = {"artist": album_artists, "album": album_name, "__numtracks": str(len(tracks)), "#exact": True}
            if year:
                ai["year"] = year
            return (ai, tracks)
        return None

    def _find_spotify_ids(self, q):
        import json, os, subprocess, sys
        env = os.environ.copy()
        env["PYTHONPATH"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "libs") + ":" + env.get("PYTHONPATH", "")
        sc = (
            "import asyncio, json, sys\n"
            "from spotapi import Public, close_query_clients\n"
            "async def main():\n"
            "    found, seen = [], set()\n"
            "    pub = Public()\n"
            "    for kind, fn in (('album', pub.search_albums), ('track', pub.search_tracks)):\n"
            "        gen = fn(sys.argv[1], limit=3)\n"
            "        try:\n"
            "            async for page in gen:\n"
            "                for it in (page if isinstance(page, list) else [page]):\n"
            "                    uri = str(getattr(it, 'uri', '') or '')\n"
            "                    iid = uri.split(':')[-1] if ':' in uri else str(getattr(it, 'id', '') or '')\n"
            "                    if len(iid) == 22 and (kind, iid) not in seen:\n"
            "                        seen.add((kind, iid))\n"
            "                        found.append([kind, iid])\n"
            "                    if len(found) >= 5: break\n"
            "                break\n"
            "        except Exception: pass\n"
            "        finally:\n"
            "            try: await gen.aclose()\n"
            "            except Exception: pass\n"
            "        if len(found) >= 5: break\n"
            "    try: await close_query_clients()\n"
            "    except Exception: pass\n"
            "    print(json.dumps(found))\n"
            "asyncio.run(main())\n"
        )
        res = subprocess.run([sys.executable, "-c", sc, q], env=env, capture_output=True, text=True, timeout=15)
        with open("/tmp/spot_sub.log", "w") as lf:
            lf.write(f"RC={res.returncode}\nOUT={res.stdout}\nERR={res.stderr}\n")
        if res.returncode == 0 and res.stdout.strip():
            return [tuple(x) for x in json.loads(res.stdout.strip().splitlines()[-1])]
        return []

    def search(self, primary, files=None):
        q = _query(primary, files)
        if not q or YTMusic is None:
            return []
        try:
            if self.yt is None:
                self.yt = YTMusic()
            items = self.yt.search(q, filter="songs", limit=15) or []
            if len(items) < 3:
                items.extend(self.yt.search(q, limit=15) or [])
        except Exception:
            return []

        res, seen, idx = [], set(), 0
        for t in items:
            if t.get("resultType") not in ("song", "video", None):
                continue
            title = str(t.get("title", ""))
            if not title:
                continue
            artist = ", ".join(a.get("name", "") for a in (t.get("artists") or []) if a.get("name"))
            al_obj = t.get("album") or {}
            album = str(al_obj.get("name", "")) if isinstance(al_obj, dict) else ""
            key = (title.lower(), artist.lower(), album.lower())
            if key in seen:
                continue
            seen.add(key)

            year = str(t.get("year", "")) if t.get("year") else ""
            thumbs = t.get("thumbnails") or []
            art = thumbs[-1].get("url", "") if thumbs else ""
            if art and "=" in art:
                art = art.split("=")[0] + "=w600-h600-l90-rj"

            ai = {"artist": artist, "album": f"{title} — {album}" if album else title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artist}
            if album:
                ti["album"] = album
            if year:
                ai["year"] = ti["year"] = year
            if idx < 3 and art:
                im = _img(art)
                if im:
                    ti["__image"] = im
            res.append((ai, [ti]))
            idx += 1
        return res

    def retrieve(self, info):
        return info, [dict(info)]

class ItunesSource:
    name = "iTunes / Apple Music"
    tooltip = "Search song metadata and cover art via iTunes"
    group_by = ["title"]
    preferences = []

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def search(self, primary, files=None):
        q = _query(primary, files)
        if not q:
            return []
        try:
            items = requests.get(ITUNES_API, params={"term": q, "entity": "song", "limit": 20}, timeout=10).json().get("results", [])
        except Exception:
            return []

        res = []
        for idx, t in enumerate(items):
            artist, album, title = str(t.get("artistName", "")), str(t.get("collectionName", "")), str(t.get("trackName", ""))
            year = str(t.get("releaseDate", ""))[:4] if t.get("releaseDate") else ""
            genre = str(t.get("primaryGenreName", ""))
            art = str(t.get("artworkUrl100", "")).replace("100x100bb", "600x600bb")
            ai = {"artist": artist, "album": f"{title} — {album}" if album else title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artist, "album": album}
            if year:
                ai["year"] = ti["year"] = year
            if genre:
                ai["genre"] = ti["genre"] = genre
            if t.get("trackNumber"):
                ti["track"] = str(t["trackNumber"])
            if idx < 3 and art:
                im = _img(art)
                if im:
                    ti["__image"] = im
            res.append((ai, [ti]))
        return res

    def retrieve(self, info):
        return info, [dict(info)]

class DeezerSource:
    name = "Deezer"
    tooltip = "Search song metadata and cover art via Deezer"
    group_by = ["title"]
    preferences = []

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def search(self, primary, files=None):
        q = _query(primary, files)
        if not q:
            return []
        try:
            items = requests.get(DEEZER_API, params={"q": q, "limit": 20}, timeout=10).json().get("data", [])
        except Exception:
            return []

        res = []
        for idx, t in enumerate(items):
            artist = str(t.get("artist", {}).get("name", ""))
            al_obj = t.get("album", {})
            album, title = str(al_obj.get("title", "")), str(t.get("title", ""))
            art = str(al_obj.get("cover_xl") or al_obj.get("cover_big") or "")
            ai = {"artist": artist, "album": f"{title} — {album}" if album else title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artist, "album": album}
            if t.get("track_position"):
                ti["track"] = str(t["track_position"])
            if idx < 3 and art:
                im = _img(art)
                if im:
                    ti["__image"] = im
            res.append((ai, [ti]))
        return res

    def retrieve(self, info):
        return info, [dict(info)]

class LrclibSource:
    name = "LRCLIB (Lyrics & Metadata)"
    tooltip = "Search song metadata and lyrics via LRCLIB"
    group_by = ["title"]
    preferences = []

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def search(self, primary, files=None):
        q = _query(primary, files)
        if not q:
            return []
        try:
            data = requests.get(LRCLIB_API, params={"q": q}, headers={"User-Agent": "puddletag-plugin/1.0"}, timeout=10).json()
        except Exception:
            return []
        if not isinstance(data, list):
            return []

        res = []
        for t in data[:15]:
            artist, album, title = str(t.get("artistName", "")), str(t.get("albumName", "")), str(t.get("trackName", ""))
            lyrics = t.get("plainLyrics") or t.get("syncedLyrics") or ""
            ai = {"artist": artist, "album": f"{title} — {album}" if album else title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artist, "album": album}
            if lyrics:
                ti["unsyncedlyrics"] = str(lyrics)
            res.append((ai, [ti]))
        return res

    def retrieve(self, info):
        return info, [dict(info)]


class SpotifySource:
    name = "Spotify"
    tooltip = "Search songs/albums on Spotify or paste a Spotify URL (no API key required)"
    group_by = ["album", "artist"]
    preferences = []

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def _fetch_embed(self, kind, item_id, load_cover=False):
        import base64 as b64, json
        embed_url = "https://open." + "spotify" + f".com/embed/{kind}/{item_id}"
        headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0",
            "Accept-Language": "en-US,en;q=0.9",
        }
        r = requests.get(embed_url, headers=headers, timeout=10)
        if r.status_code != 200:
            return None

        entity = None
        m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', r.text, re.DOTALL)
        if m:
            try:
                data = json.loads(m.group(1))
                entity = data.get("props", {}).get("pageProps", {}).get("state", {}).get("data", {}).get("entity", {})
            except Exception:
                pass

        if not entity:
            m2 = re.search(r'<script id="initial-state" type="text/plain">(.*?)</script>', r.text, re.DOTALL)
            if m2:
                try:
                    raw = b64.b64decode(m2.group(1).strip()).decode("utf-8", errors="ignore")
                    data = json.loads(raw)
                    entity = data.get("data", {}).get("entity", {})
                except Exception:
                    pass

        if not entity:
            return None

        cover_imgs = (entity.get("coverArt") or {}).get("sources") or (entity.get("visualIdentity") or {}).get("image") or []
        first_img = next(iter(cover_imgs), {}) if isinstance(cover_imgs, list) else {}
        art_url = first_img.get("url", "") if isinstance(first_img, dict) else ""
        im = _img(art_url) if (load_cover and art_url) else None

        rel_date = str((entity.get("releaseDate") or {}).get("isoString", ""))
        year = rel_date[:4] if len(rel_date) >= 4 else ""

        if kind == "track":
            title = str(entity.get("name", "") or entity.get("title", ""))
            artists = ", ".join(a.get("name", "") for a in (entity.get("artists") or []) if a.get("name")) or str(entity.get("subtitle", ""))
            if not title:
                return None
            ai = {"artist": artists, "album": title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artists}
            if year:
                ai["year"] = ti["year"] = year
            if im:
                ti["__image"] = im
            return (ai, [ti])

        if kind == "album":
            album_name = str(entity.get("name", "") or entity.get("title", ""))
            album_artists = ", ".join(a.get("name", "") for a in (entity.get("artists") or []) if a.get("name")) or str(entity.get("subtitle", ""))
            track_list = entity.get("trackList") or []
            tracks = []
            for idx, tr in enumerate(track_list, 1):
                t_title = str(tr.get("title", ""))
                t_artist = str(tr.get("subtitle", "")) or album_artists
                if not t_title:
                    continue
                ti = {"title": t_title, "artist": t_artist, "album": album_name, "track": str(idx)}
                if year:
                    ti["year"] = year
                if im:
                    ti["__image"] = im
                tracks.append(ti)
            if not tracks:
                return None
            ai = {"artist": album_artists, "album": album_name, "__numtracks": str(len(tracks)), "#exact": True}
            if year:
                ai["year"] = year
            return (ai, tracks)
        return None

    def _find_spotify_ids(self, q):
        import json, os, subprocess, sys
        env = os.environ.copy()
        env["PYTHONPATH"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "libs") + ":" + env.get("PYTHONPATH", "")
        sc = (
            "import asyncio, json, sys\n"
            "from spotapi import Public, close_query_clients\n"
            "async def main():\n"
            "    found, seen = [], set()\n"
            "    pub = Public()\n"
            "    for kind, fn in (('album', pub.search_albums), ('track', pub.search_tracks)):\n"
            "        gen = fn(sys.argv[1], limit=3)\n"
            "        try:\n"
            "            async for page in gen:\n"
            "                for it in (page if isinstance(page, list) else [page]):\n"
            "                    uri = str(getattr(it, 'uri', '') or '')\n"
            "                    iid = uri.split(':')[-1] if ':' in uri else str(getattr(it, 'id', '') or '')\n"
            "                    if len(iid) == 22 and (kind, iid) not in seen:\n"
            "                        seen.add((kind, iid))\n"
            "                        found.append([kind, iid])\n"
            "                    if len(found) >= 5: break\n"
            "                break\n"
            "        except Exception: pass\n"
            "        finally:\n"
            "            try: await gen.aclose()\n"
            "            except Exception: pass\n"
            "        if len(found) >= 5: break\n"
            "    try: await close_query_clients()\n"
            "    except Exception: pass\n"
            "    print(json.dumps(found))\n"
            "asyncio.run(main())\n"
        )
        res = subprocess.run([sys.executable, "-c", sc, q], env=env, capture_output=True, text=True, timeout=15)
        with open("/tmp/spot_sub.log", "w") as lf:
            lf.write(f"RC={res.returncode}\nOUT={res.stdout}\nERR={res.stderr}\n")
        if res.returncode == 0 and res.stdout.strip():
            return [tuple(x) for x in json.loads(res.stdout.strip().splitlines()[-1])]
        return []

    def search(self, primary, files=None):
        q = _query(primary, files)
        if not q or YTMusic is None:
            return []
        try:
            if self.yt is None:
                self.yt = YTMusic()
            items = self.yt.search(q, filter="songs", limit=15) or []
            if len(items) < 3:
                items.extend(self.yt.search(q, limit=15) or [])
        except Exception:
            return []

        res, seen, idx = [], set(), 0
        for t in items:
            if t.get("resultType") not in ("song", "video", None):
                continue
            title = str(t.get("title", ""))
            if not title:
                continue
            artist = ", ".join(a.get("name", "") for a in (t.get("artists") or []) if a.get("name"))
            al_obj = t.get("album") or {}
            album = str(al_obj.get("name", "")) if isinstance(al_obj, dict) else ""
            key = (title.lower(), artist.lower(), album.lower())
            if key in seen:
                continue
            seen.add(key)

            year = str(t.get("year", "")) if t.get("year") else ""
            thumbs = t.get("thumbnails") or []
            art = thumbs[-1].get("url", "") if thumbs else ""
            if art and "=" in art:
                art = art.split("=")[0] + "=w600-h600-l90-rj"

            ai = {"artist": artist, "album": f"{title} — {album}" if album else title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artist}
            if album:
                ti["album"] = album
            if year:
                ai["year"] = ti["year"] = year
            if idx < 3 and art:
                im = _img(art)
                if im:
                    ti["__image"] = im
            res.append((ai, [ti]))
            idx += 1
        return res

    def retrieve(self, info):
        return info, [dict(info)]

class ItunesSource:
    name = "iTunes / Apple Music"
    tooltip = "Search song metadata and cover art via iTunes"
    group_by = ["title"]
    preferences = []

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def search(self, primary, files=None):
        q = _query(primary, files)
        if not q:
            return []
        try:
            items = requests.get(ITUNES_API, params={"term": q, "entity": "song", "limit": 20}, timeout=10).json().get("results", [])
        except Exception:
            return []

        res = []
        for idx, t in enumerate(items):
            artist, album, title = str(t.get("artistName", "")), str(t.get("collectionName", "")), str(t.get("trackName", ""))
            year = str(t.get("releaseDate", ""))[:4] if t.get("releaseDate") else ""
            genre = str(t.get("primaryGenreName", ""))
            art = str(t.get("artworkUrl100", "")).replace("100x100bb", "600x600bb")
            ai = {"artist": artist, "album": f"{title} — {album}" if album else title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artist, "album": album}
            if year:
                ai["year"] = ti["year"] = year
            if genre:
                ai["genre"] = ti["genre"] = genre
            if t.get("trackNumber"):
                ti["track"] = str(t["trackNumber"])
            if idx < 3 and art:
                im = _img(art)
                if im:
                    ti["__image"] = im
            res.append((ai, [ti]))
        return res

    def retrieve(self, info):
        return info, [dict(info)]

class DeezerSource:
    name = "Deezer"
    tooltip = "Search song metadata and cover art via Deezer"
    group_by = ["title"]
    preferences = []

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def search(self, primary, files=None):
        q = _query(primary, files)
        if not q:
            return []
        try:
            items = requests.get(DEEZER_API, params={"q": q, "limit": 20}, timeout=10).json().get("data", [])
        except Exception:
            return []

        res = []
        for idx, t in enumerate(items):
            artist = str(t.get("artist", {}).get("name", ""))
            al_obj = t.get("album", {})
            album, title = str(al_obj.get("title", "")), str(t.get("title", ""))
            art = str(al_obj.get("cover_xl") or al_obj.get("cover_big") or "")
            ai = {"artist": artist, "album": f"{title} — {album}" if album else title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artist, "album": album}
            if t.get("track_position"):
                ti["track"] = str(t["track_position"])
            if idx < 3 and art:
                im = _img(art)
                if im:
                    ti["__image"] = im
            res.append((ai, [ti]))
        return res

    def retrieve(self, info):
        return info, [dict(info)]

class LrclibSource:
    name = "LRCLIB (Lyrics & Metadata)"
    tooltip = "Search song metadata and lyrics via LRCLIB"
    group_by = ["title"]
    preferences = []

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def search(self, primary, files=None):
        q = _query(primary, files)
        if not q:
            return []
        try:
            data = requests.get(LRCLIB_API, params={"q": q}, headers={"User-Agent": "puddletag-plugin/1.0"}, timeout=10).json()
        except Exception:
            return []
        if not isinstance(data, list):
            return []

        res = []
        for t in data[:15]:
            artist, album, title = str(t.get("artistName", "")), str(t.get("albumName", "")), str(t.get("trackName", ""))
            lyrics = t.get("plainLyrics") or t.get("syncedLyrics") or ""
            ai = {"artist": artist, "album": f"{title} — {album}" if album else title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artist, "album": album}
            if lyrics:
                ti["unsyncedlyrics"] = str(lyrics)
            res.append((ai, [ti]))
        return res

    def retrieve(self, info):
        return info, [dict(info)]


class SpotifySource:
    name = "Spotify"
    tooltip = "Search songs/albums on Spotify or paste a Spotify URL (no API key required)"
    group_by = ["album", "artist"]
    preferences = []

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def _fetch_embed(self, kind, item_id, load_cover=False):
        import base64 as b64, json
        embed_url = "https://open." + "spotify" + f".com/embed/{kind}/{item_id}"
        headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0",
            "Accept-Language": "en-US,en;q=0.9",
        }
        r = requests.get(embed_url, headers=headers, timeout=10)
        if r.status_code != 200:
            return None

        entity = None
        m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', r.text, re.DOTALL)
        if m:
            try:
                data = json.loads(m.group(1))
                entity = data.get("props", {}).get("pageProps", {}).get("state", {}).get("data", {}).get("entity", {})
            except Exception:
                pass

        if not entity:
            m2 = re.search(r'<script id="initial-state" type="text/plain">(.*?)</script>', r.text, re.DOTALL)
            if m2:
                try:
                    raw = b64.b64decode(m2.group(1).strip()).decode("utf-8", errors="ignore")
                    data = json.loads(raw)
                    entity = data.get("data", {}).get("entity", {})
                except Exception:
                    pass

        if not entity:
            return None

        cover_imgs = (entity.get("coverArt") or {}).get("sources") or (entity.get("visualIdentity") or {}).get("image") or []
        first_img = next(iter(cover_imgs), {}) if isinstance(cover_imgs, list) else {}
        art_url = first_img.get("url", "") if isinstance(first_img, dict) else ""
        im = _img(art_url) if (load_cover and art_url) else None

        rel_date = str((entity.get("releaseDate") or {}).get("isoString", ""))
        year = rel_date[:4] if len(rel_date) >= 4 else ""

        if kind == "track":
            title = str(entity.get("name", "") or entity.get("title", ""))
            artists = ", ".join(a.get("name", "") for a in (entity.get("artists") or []) if a.get("name")) or str(entity.get("subtitle", ""))
            if not title:
                return None
            ai = {"artist": artists, "album": title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artists}
            if year:
                ai["year"] = ti["year"] = year
            if im:
                ti["__image"] = im
            return (ai, [ti])

        if kind == "album":
            album_name = str(entity.get("name", "") or entity.get("title", ""))
            album_artists = ", ".join(a.get("name", "") for a in (entity.get("artists") or []) if a.get("name")) or str(entity.get("subtitle", ""))
            track_list = entity.get("trackList") or []
            tracks = []
            for idx, tr in enumerate(track_list, 1):
                t_title = str(tr.get("title", ""))
                t_artist = str(tr.get("subtitle", "")) or album_artists
                if not t_title:
                    continue
                ti = {"title": t_title, "artist": t_artist, "album": album_name, "track": str(idx)}
                if year:
                    ti["year"] = year
                if im:
                    ti["__image"] = im
                tracks.append(ti)
            if not tracks:
                return None
            ai = {"artist": album_artists, "album": album_name, "__numtracks": str(len(tracks)), "#exact": True}
            if year:
                ai["year"] = year
            return (ai, tracks)
        return None

    def _find_spotify_ids(self, q):
        import json, subprocess, sys
        libs = "/home/amer/.config/puddletag/plugins/multisource/libs"
        script = """
import asyncio, json, sys
sys.path.insert(0, %r)
from spotapi import Public, close_query_clients

async def main():
    found, seen = [], set()
    pub = Public()
    for kind, fn in (("album", pub.search_albums), ("track", pub.search_tracks)):
        gen = fn(sys.argv[1], limit=3)
        try:
            async for page in gen:
                for it in (page if isinstance(page, list) else [page]):
                    uri = str(getattr(it, "uri", "") or "")
                    iid = uri.split(":")[-1] if ":" in uri else str(getattr(it, "id", "") or "")
                    if len(iid) == 22 and (kind, iid) not in seen:
                        seen.add((kind, iid))
                        found.append([kind, iid])
                    if len(found) >= 5:
                        break
                break
        except Exception:
            pass
        finally:
            try:
                await gen.aclose()
            except Exception:
                pass
        if len(found) >= 5:
            break
    try:
        await close_query_clients()
    except Exception:
        pass
    print(json.dumps(found))

asyncio.run(main())
""" % libs
        try:
            out = subprocess.check_output([sys.executable, "-c", script, q], timeout=15)
            return [tuple(x) for x in json.loads(out.decode("utf-8"))]
        except Exception:
            return []

    def search(self, primary, files=None):
        q = primary.strip() if isinstance(primary, str) and primary.strip() else (_query(primary, files) if files else "")
        if not q:
            return []
        m = re.search(r"spotify[:/](?:intl-[a-z]+/)?(track|album)[:/]([A-Za-z0-9]{22})", q)
        targets = [(m.group(1), m.group(2))] if m else self._find_spotify_ids(q)
        res = []
        for idx, (kind, item_id) in enumerate(targets):
            try:
                entry = self._fetch_embed(kind, item_id, load_cover=(idx < 3))
                if entry:
                    res.append(entry)
            except Exception:
                continue
        return res

    def retrieve(self, info):
        return info, [dict(info)]

class ItunesSource:
    name = "iTunes / Apple Music"
    tooltip = "Search song metadata and cover art via iTunes"
    group_by = ["title"]
    preferences = []

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def search(self, primary, files=None):
        q = _query(primary, files)
        if not q:
            return []
        try:
            items = requests.get(ITUNES_API, params={"term": q, "entity": "song", "limit": 20}, timeout=10).json().get("results", [])
        except Exception:
            return []

        res = []
        for idx, t in enumerate(items):
            artist, album, title = str(t.get("artistName", "")), str(t.get("collectionName", "")), str(t.get("trackName", ""))
            year = str(t.get("releaseDate", ""))[:4] if t.get("releaseDate") else ""
            genre = str(t.get("primaryGenreName", ""))
            art = str(t.get("artworkUrl100", "")).replace("100x100bb", "600x600bb")
            ai = {"artist": artist, "album": f"{title} — {album}" if album else title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artist, "album": album}
            if year:
                ai["year"] = ti["year"] = year
            if genre:
                ai["genre"] = ti["genre"] = genre
            if t.get("trackNumber"):
                ti["track"] = str(t["trackNumber"])
            if idx < 3 and art:
                im = _img(art)
                if im:
                    ti["__image"] = im
            res.append((ai, [ti]))
        return res

    def retrieve(self, info):
        return info, [dict(info)]

class DeezerSource:
    name = "Deezer"
    tooltip = "Search song metadata and cover art via Deezer"
    group_by = ["title"]
    preferences = []

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def search(self, primary, files=None):
        q = _query(primary, files)
        if not q:
            return []
        try:
            items = requests.get(DEEZER_API, params={"q": q, "limit": 20}, timeout=10).json().get("data", [])
        except Exception:
            return []

        res = []
        for idx, t in enumerate(items):
            artist = str(t.get("artist", {}).get("name", ""))
            al_obj = t.get("album", {})
            album, title = str(al_obj.get("title", "")), str(t.get("title", ""))
            art = str(al_obj.get("cover_xl") or al_obj.get("cover_big") or "")
            ai = {"artist": artist, "album": f"{title} — {album}" if album else title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artist, "album": album}
            if t.get("track_position"):
                ti["track"] = str(t["track_position"])
            if idx < 3 and art:
                im = _img(art)
                if im:
                    ti["__image"] = im
            res.append((ai, [ti]))
        return res

    def retrieve(self, info):
        return info, [dict(info)]

class LrclibSource:
    name = "LRCLIB (Lyrics & Metadata)"
    tooltip = "Search song metadata and lyrics via LRCLIB"
    group_by = ["title"]
    preferences = []

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def search(self, primary, files=None):
        q = _query(primary, files)
        if not q:
            return []
        try:
            data = requests.get(LRCLIB_API, params={"q": q}, headers={"User-Agent": "puddletag-plugin/1.0"}, timeout=10).json()
        except Exception:
            return []
        if not isinstance(data, list):
            return []

        res = []
        for t in data[:15]:
            artist, album, title = str(t.get("artistName", "")), str(t.get("albumName", "")), str(t.get("trackName", ""))
            lyrics = t.get("plainLyrics") or t.get("syncedLyrics") or ""
            ai = {"artist": artist, "album": f"{title} — {album}" if album else title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artist, "album": album}
            if lyrics:
                ti["unsyncedlyrics"] = str(lyrics)
            res.append((ai, [ti]))
        return res

    def retrieve(self, info):
        return info, [dict(info)]


class SpotifySource:
    name = "Spotify"
    tooltip = "Search songs/albums on Spotify or paste a Spotify URL (no API key required)"
    group_by = ["album", "artist"]
    preferences = []

    def applyPrefs(self, prefs):
        pass

    def keyword_search(self, text):
        return self.search(text)

    def _fetch_embed(self, kind, item_id, load_cover=False):
        import base64 as b64, json
        embed_url = "https://open." + "spotify" + f".com/embed/{kind}/{item_id}"
        headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0",
            "Accept-Language": "en-US,en;q=0.9",
        }
        r = requests.get(embed_url, headers=headers, timeout=10)
        if r.status_code != 200:
            return None

        entity = None
        m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', r.text, re.DOTALL)
        if m:
            try:
                data = json.loads(m.group(1))
                entity = data.get("props", {}).get("pageProps", {}).get("state", {}).get("data", {}).get("entity", {})
            except Exception:
                pass

        if not entity:
            m2 = re.search(r'<script id="initial-state" type="text/plain">(.*?)</script>', r.text, re.DOTALL)
            if m2:
                try:
                    raw = b64.b64decode(m2.group(1).strip()).decode("utf-8", errors="ignore")
                    data = json.loads(raw)
                    entity = data.get("data", {}).get("entity", {})
                except Exception:
                    pass

        if not entity:
            return None

        cover_imgs = (entity.get("coverArt") or {}).get("sources") or (entity.get("visualIdentity") or {}).get("image") or []
        first_img = next(iter(cover_imgs), {}) if isinstance(cover_imgs, list) else {}
        art_url = first_img.get("url", "") if isinstance(first_img, dict) else ""
        im = _img(art_url) if (load_cover and art_url) else None

        rel_date = str((entity.get("releaseDate") or {}).get("isoString", ""))
        year = rel_date[:4] if len(rel_date) >= 4 else ""

        if kind == "track":
            title = str(entity.get("name", "") or entity.get("title", ""))
            artists = ", ".join(a.get("name", "") for a in (entity.get("artists") or []) if a.get("name")) or str(entity.get("subtitle", ""))
            if not title:
                return None
            ai = {"artist": artists, "album": title, "__numtracks": "1", "#exact": True}
            ti = {"title": title, "artist": artists}
            if year:
                ai["year"] = ti["year"] = year
            if im:
                ti["__image"] = im
            return (ai, [ti])

        if kind == "album":
            album_name = str(entity.get("name", "") or entity.get("title", ""))
            album_artists = ", ".join(a.get("name", "") for a in (entity.get("artists") or []) if a.get("name")) or str(entity.get("subtitle", ""))
            track_list = entity.get("trackList") or []
            tracks = []
            for idx, tr in enumerate(track_list, 1):
                t_title = str(tr.get("title", ""))
                t_artist = str(tr.get("subtitle", "")) or album_artists
                if not t_title:
                    continue
                ti = {"title": t_title, "artist": t_artist, "album": album_name, "track": str(idx)}
                if year:
                    ti["year"] = year
                if im:
                    ti["__image"] = im
                tracks.append(ti)
            if not tracks:
                return None
            ai = {"artist": album_artists, "album": album_name, "__numtracks": str(len(tracks)), "#exact": True}
            if year:
                ai["year"] = year
            return (ai, tracks)
        return None

    def _find_spotify_ids(self, q):
        import json, os, subprocess, sys
        env = os.environ.copy()
        env["PYTHONPATH"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "libs") + ":" + env.get("PYTHONPATH", "")
        sc = (
            "import asyncio, json, sys\n"
            "from spotapi import Public, close_query_clients\n"
            "async def main():\n"
            "    found, seen = [], set()\n"
            "    pub = Public()\n"
            "    for kind, fn in (('album', pub.search_albums), ('track', pub.search_tracks)):\n"
            "        gen = fn(sys.argv[1], limit=3)\n"
            "        try:\n"
            "            async for page in gen:\n"
            "                for it in (page if isinstance(page, list) else [page]):\n"
            "                    uri = str(getattr(it, 'uri', '') or '')\n"
            "                    iid = uri.split(':')[-1] if ':' in uri else str(getattr(it, 'id', '') or '')\n"
            "                    if len(iid) == 22 and (kind, iid) not in seen:\n"
            "                        seen.add((kind, iid))\n"
            "                        found.append([kind, iid])\n"
            "                    if len(found) >= 5: break\n"
            "                break\n"
            "        except Exception: pass\n"
            "        finally:\n"
            "            try: await gen.aclose()\n"
            "            except Exception: pass\n"
            "        if len(found) >= 5: break\n"
            "    try: await close_query_clients()\n"
            "    except Exception: pass\n"
            "    print(json.dumps(found))\n"
            "asyncio.run(main())\n"
        )
        res = subprocess.run([sys.executable, "-c", sc, q], env=env, capture_output=True, text=True, timeout=15)
        if res.returncode == 0 and res.stdout.strip():
            return [tuple(x) for x in json.loads(res.stdout.strip().splitlines()[-1])]
        return []

    def search(self, primary, files=None):
        q = _query(primary, files)
        if not q:
            return []

        m_url = re.search(r"spotify\.com/(?:intl-[a-z]+/)?(track|album)/([A-Za-z0-9]{22})", q)
        if not m_url:
            m_url = re.search(r"spotify:(track|album):([A-Za-z0-9]{22})", q)

        targets = [(m_url.group(1), m_url.group(2))] if m_url else self._find_spotify_ids(q)

        res = []
        for idx, (kind, item_id) in enumerate(targets):
            try:
                entry = self._fetch_embed(kind, item_id, load_cover=(idx < 3))
                if entry:
                    res.append(entry)
            except Exception:
                continue
        return res

    def retrieve(self, info):
        return info, [dict(info)]

tagsources = [YoutubeMusicSource, ItunesSource, DeezerSource, SpotifySource, LrclibSource]
