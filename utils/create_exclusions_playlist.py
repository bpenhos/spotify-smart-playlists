# utils/create_exclusions_playlist.py
import os
import psycopg2
from datetime import datetime
from utils.logger import log_event
from utils.spotify_auth import get_spotify_client
from utils.db_utils import get_db_connection

def ensure_exclusions_playlist(sp):
    try:
        conn = get_db_connection()
        log_event("init", "🔌 Connected to DB.")
        cur = conn.cursor()
        cur.execute("SELECT playlist_id FROM playlist_mappings WHERE slug = 'exclusions'")
        result = cur.fetchone()
        log_event("init", f"🧪 Checked for existing exclusions playlist. Found: {result}")

        if result:
            log_event("init", "✅ Exclusions playlist already exists in DB.")
            return

        log_event("init", "📋 Creating 'exclusions' playlist via /me/playlists.")
        playlist = sp._post("me/playlists", payload={"name": "exclusions", "public": False})
        snapshot_id = playlist["snapshot_id"]
        playlist_url = playlist["external_urls"]["spotify"]
        log_event("init", f"📋 Created Spotify playlist: {playlist_url}")

        log_event("init", f"📌 Inserting playlist: slug='exclusions', name='exclusions'")
        log_event("init", "📝 Inserting new playlist record into DB.")
        cur.execute("""
            INSERT INTO playlist_mappings (slug, name, playlist_id, status, rules, track_count, last_synced_at, is_dynamic, snapshot_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            "exclusions",
            "exclusions",
            playlist_url,
            "active",
            "{}",
            0,
            datetime.utcnow(),
            False,
            snapshot_id
        ))
        conn.commit()

        log_event("init", f"🎯 Created exclusions playlist and added to DB: {playlist_url}")
    except Exception as e:
        if 'conn' in locals():
            conn.rollback()
        log_event("init", f"❌ Error ensuring exclusions playlist: {e}", level="error")
        print(f"ERROR creating exclusions playlist: {e}")
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()
