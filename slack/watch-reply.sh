#!/usr/bin/env bash
# Wait for someone else to answer a message that was just sent, polling with a growing interval.
#
#   watch-reply.sh <channel-id> <sent-ts> [thread-ts]
#
# <sent-ts> is the timestamp of the message we sent. Pass [thread-ts] when it was sent as a thread
# reply; without it, both the channel (or DM) after <sent-ts> and the thread opened on <sent-ts> are
# watched. Prints the new messages as JSON lines and exits 0 when someone answers, or exits 2 when
# the schedule runs out with no answer. Intervals in minutes come from WATCH_SCHEDULE (default
# "1 2 3 5 8 13", about 32 minutes in total).
set -uo pipefail

channel="${1:?channel id}"
sent_ts="${2:?timestamp of the message that was sent}"
thread_ts="${3:-}"
schedule="${WATCH_SCHEDULE:-1 2 3 5 8 13}"

new_messages() {
  local out
  if [ -n "$thread_ts" ]; then
    out=$(slackcli conversations read "$channel" --thread-ts "$thread_ts" --oldest "$sent_ts" \
      --exclude-self --json 2>/dev/null)
  else
    out=$( {
      slackcli conversations read "$channel" --oldest "$sent_ts" --exclude-self --json 2>/dev/null
      slackcli conversations read "$channel" --thread-ts "$sent_ts" --oldest "$sent_ts" \
        --exclude-self --json 2>/dev/null
    } )
  fi
  # A thread read always carries its parent, so keep only what came after the sent message.
  printf '%s\n' "$out" | jq -c --arg ts "$sent_ts" \
    '.messages[]? | select((.ts | tonumber) > ($ts | tonumber)) | {ts, user, text}' 2>/dev/null \
    | sort -u
}

waited=0
for minutes in $schedule; do
  sleep $((minutes * 60))
  waited=$((waited + minutes))
  replies=$(new_messages)
  if [ -n "$replies" ]; then
    echo "Answer after ~${waited} min:"
    printf '%s\n' "$replies"
    exit 0
  fi
done

echo "No answer after ~${waited} min (channel $channel, message $sent_ts)."
exit 2
