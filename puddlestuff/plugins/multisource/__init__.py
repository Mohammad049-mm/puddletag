<<<<<<< HEAD
import os
import re
import sys
=======
import os, re, sys
>>>>>>> e889c409875786212905e418415b31ba1767bc05

plugin_libs = os.path.join(os.path.dirname(__file__), "libs")
if os.path.exists(plugin_libs) and plugin_libs not in sys.path:
    sys.path.insert(0, plugin_libs)

import requests
<<<<<<< HEAD

=======
>>>>>>> e889c409875786212905e418415b31ba1767bc05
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

tagsources = [YoutubeMusicSource, ItunesSource, DeezerSource, LrclibSource]
