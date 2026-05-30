"""ReccoBeats API client.

Spotify deprecated `/v1/audio-features` and `/v1/recommendations` for new apps,
so we use ReccoBeats (https://reccobeats.com) for those two capabilities.

Everything is keyed by Spotify track ID at the public boundary so the rest of
app.py doesn't need to know that ReccoBeats has its own internal UUIDs.
"""

import re
import requests

BASE_URL = "https://api.reccobeats.com/v1"
DEFAULT_TIMEOUT = 12

_SPOTIFY_HREF_RE = re.compile(r"open\.spotify\.com/track/([A-Za-z0-9]+)")


def _spotify_id_from_href(href):
    if not href:
        return None
    m = _SPOTIFY_HREF_RE.search(href)
    return m.group(1) if m else None


def lookup_tracks_by_spotify_ids(spotify_ids):
    """Map Spotify track IDs -> ReccoBeats track records.

    ReccoBeats accepts up to ~40 ids per call; we batch defensively.
    Returns dict: { spotify_id: reccobeats_track_dict }.
    """
    out = {}
    ids = [sid for sid in spotify_ids if sid]
    if not ids:
        return out

    for i in range(0, len(ids), 40):
        batch = ids[i:i + 40]
        try:
            r = requests.get(
                f"{BASE_URL}/track",
                params={"ids": ",".join(batch)},
                headers={"Accept": "application/json"},
                timeout=DEFAULT_TIMEOUT,
            )
            if not r.ok:
                print(f"ReccoBeats track lookup error {r.status_code}: {r.text[:200]}")
                continue
            for item in r.json().get("content", []):
                sid = _spotify_id_from_href(item.get("href"))
                if sid:
                    out[sid] = item
        except Exception as e:
            print(f"ReccoBeats track lookup exception: {e}")
    return out


def get_audio_features_by_spotify_ids(spotify_ids):
    """Return audio features keyed by Spotify ID.

    Output dict matches the shape app.py already expects (same keys as the
    legacy Spotify audio-features response): energy, valence, danceability,
    acousticness, instrumentalness, speechiness, loudness, mode, tempo, key,
    liveness, id (Spotify id), uri (Spotify uri).
    """
    tracks = lookup_tracks_by_spotify_ids(spotify_ids)
    if not tracks:
        return {}

    # ReccoBeats UUID -> Spotify ID
    recco_to_spotify = {t["id"]: sid for sid, t in tracks.items() if t.get("id")}
    recco_ids = list(recco_to_spotify.keys())

    features_map = {}
    for i in range(0, len(recco_ids), 40):
        batch = recco_ids[i:i + 40]
        try:
            r = requests.get(
                f"{BASE_URL}/audio-features",
                params={"ids": ",".join(batch)},
                headers={"Accept": "application/json"},
                timeout=DEFAULT_TIMEOUT,
            )
            if not r.ok:
                print(f"ReccoBeats audio-features error {r.status_code}: {r.text[:200]}")
                continue
            for af in r.json().get("content", []):
                sid = recco_to_spotify.get(af.get("id"))
                if not sid:
                    sid = _spotify_id_from_href(af.get("href"))
                if not sid:
                    continue
                features_map[sid] = {
                    "id": sid,
                    "uri": f"spotify:track:{sid}",
                    "energy": af.get("energy"),
                    "valence": af.get("valence"),
                    "danceability": af.get("danceability"),
                    "acousticness": af.get("acousticness"),
                    "instrumentalness": af.get("instrumentalness"),
                    "speechiness": af.get("speechiness"),
                    "loudness": af.get("loudness"),
                    "mode": af.get("mode"),
                    "tempo": af.get("tempo"),
                    "key": af.get("key"),
                    "liveness": af.get("liveness"),
                }
        except Exception as e:
            print(f"ReccoBeats audio-features exception: {e}")
    return features_map


def _feature_filter_params(target_features):
    """Translate LLM target features into ReccoBeats min/max filter params.

    Use a band around each target so we don't over-constrain and end up empty.
    """
    if not target_features:
        return {}

    params = {}

    def band(value, half_width, lo, hi):
        return max(lo, value - half_width), min(hi, value + half_width)

    energy = target_features.get("energy")
    if energy is not None:
        mn, mx = band(float(energy), 0.25, 0.0, 1.0)
        params["minEnergy"], params["maxEnergy"] = round(mn, 3), round(mx, 3)

    valence = target_features.get("valence")
    if valence is not None:
        mn, mx = band(float(valence), 0.25, 0.0, 1.0)
        params["minValence"], params["maxValence"] = round(mn, 3), round(mx, 3)

    danceability = target_features.get("danceability")
    if danceability is not None:
        mn, mx = band(float(danceability), 0.25, 0.0, 1.0)
        params["minDanceability"], params["maxDanceability"] = round(mn, 3), round(mx, 3)

    tempo = target_features.get("tempo")
    if tempo is not None:
        mn, mx = band(float(tempo), 30.0, 40.0, 220.0)
        params["minTempo"], params["maxTempo"] = round(mn, 1), round(mx, 1)

    acousticness = target_features.get("acousticness")
    if acousticness is not None:
        mn, mx = band(float(acousticness), 0.3, 0.0, 1.0)
        params["minAcousticness"], params["maxAcousticness"] = round(mn, 3), round(mx, 3)

    return params


def get_recommendations(seed_spotify_ids, size=20, target_features=None):
    """Get ReccoBeats recommendations seeded by Spotify track IDs.

    Returns list of dicts shaped like ReccoBeats track records (have `href`
    with the Spotify URL — caller can extract Spotify ID via
    `spotify_id_from_href` to enrich with full Spotify metadata).
    """
    seeds = [s for s in (seed_spotify_ids or []) if s]
    if not seeds:
        return []

    params = {
        "size": max(1, min(int(size), 100)),
        "seeds": ",".join(seeds[:5]),
    }
    if target_features:
        params.update(_feature_filter_params(target_features))

    try:
        r = requests.get(
            f"{BASE_URL}/track/recommendation",
            params=params,
            headers={"Accept": "application/json"},
            timeout=DEFAULT_TIMEOUT,
        )
        if not r.ok:
            print(f"ReccoBeats recommendation error {r.status_code}: {r.text[:200]}")
            # If filters are too tight ReccoBeats can return 400/empty — retry without filters
            if target_features:
                r2 = requests.get(
                    f"{BASE_URL}/track/recommendation",
                    params={"size": params["size"], "seeds": params["seeds"]},
                    headers={"Accept": "application/json"},
                    timeout=DEFAULT_TIMEOUT,
                )
                if r2.ok:
                    return r2.json().get("content", [])
            return []
        return r.json().get("content", [])
    except Exception as e:
        print(f"ReccoBeats recommendation exception: {e}")
        return []


def spotify_id_from_href(href):
    return _spotify_id_from_href(href)
