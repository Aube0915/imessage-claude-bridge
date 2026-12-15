#!/usr/bin/env python3
"""
Watch macOS chat.db for new iMessages from a specific contact.
Outputs each message to stdout so Claude Code's Monitor tool can pick it up.

Usage:
    python3 imessage-watch.py

Before running, set YOUR_HANDLE_ID below. To find it:
    sqlite3 ~/Library/Messages/chat.db \
      "SELECT ROWID, id FROM handle WHERE id LIKE '%PHONE_OR_EMAIL%'"
"""
import sqlite3
import time
import sys
import os

# ============================================================
# CONFIG — change these to match your setup
# ============================================================

CHAT_DB = os.path.expanduser("~/Library/Messages/chat.db")

# The handle_id of the person you want to watch.
# Find yours with the SQL query in the docstring above.
HANDLE_ID = None  # e.g. 353

POLL_INTERVAL = 3  # seconds between checks

# ============================================================

if HANDLE_ID is None:
    print("ERROR: set HANDLE_ID in the script first.", file=sys.stderr)
    print("Run this to find it:", file=sys.stderr)
    print('  sqlite3 ~/Library/Messages/chat.db '
          '"SELECT ROWID, id FROM handle WHERE id LIKE \'%PHONE%\'"',
          file=sys.stderr)
    sys.exit(1)


def query(sql, params=()):
    try:
        db = sqlite3.connect(f"file:{CHAT_DB}?mode=ro", uri=True)
        cur = db.execute(sql, params)
        rows = cur.fetchall()
        db.close()
        return rows
    except Exception as e:
        print(f"[imessage-watch] db error: {e}", file=sys.stderr)
        return []


def get_latest_rowid():
    rows = query(
        "SELECT MAX(ROWID) FROM message "
        "WHERE handle_id = ? AND is_from_me = 0",
        (HANDLE_ID,),
    )
    return rows[0][0] if rows and rows[0][0] else 0


def get_new_messages(since):
    return query(
        "SELECT ROWID, text, cache_has_attachments FROM message "
        "WHERE handle_id = ? AND is_from_me = 0 AND ROWID > ? "
        "ORDER BY ROWID",
        (HANDLE_ID, since),
    )


last = get_latest_rowid()
print(f"[imessage-watch] watching handle_id={HANDLE_ID} from ROWID {last}",
      flush=True)

while True:
    for rowid, text, attach in get_new_messages(last):
        if text:
            print(f"[iMessage] {text}", flush=True)
        elif attach:
            print("[iMessage] (attachment)", flush=True)
        else:
            print("[iMessage] (reaction/tapback)", flush=True)
        last = rowid
    time.sleep(POLL_INTERVAL)
