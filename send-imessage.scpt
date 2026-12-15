-- Send an iMessage via AppleScript.
-- Usage: osascript send-imessage.scpt "+1234567890" "Hello!"
-- Works without MCP — just needs Messages.app logged in.

on run argv
    set targetID to item 1 of argv
    set messageText to item 2 of argv

    tell application "Messages"
        set targetService to 1st account whose service type = iMessage
        set targetBuddy to participant targetID of targetService
        send messageText to targetBuddy
    end tell
end run
