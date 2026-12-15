#!/bin/bash
# Find the handle_id for a phone number or email in chat.db.
# Usage: bash find-handle-id.sh 13612345678

if [ -z "$1" ]; then
    echo "Usage: bash find-handle-id.sh <phone-or-email>"
    echo "Example: bash find-handle-id.sh 13612345678"
    exit 1
fi

sqlite3 ~/Library/Messages/chat.db \
    "SELECT ROWID, id FROM handle WHERE id LIKE '%$1%'"
