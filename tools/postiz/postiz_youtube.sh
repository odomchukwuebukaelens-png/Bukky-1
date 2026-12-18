#!/bin/bash
# Schedule YouTube uploads through a self-hosted Postiz public API.
#   POSTIZ_URL=https://yourname.duckdns.org ./postiz_youtube.sh channels
#   POSTIZ_URL=... ./postiz_youtube.sh schedule video.mp4 "Title" desc.txt 2026-12-20T15:00:00.000Z public thumb.jpg "tag1,tag2" [channel_id]
# The API key is added by this environment's network proxy; never write it into a file.
set -euo pipefail
: "${POSTIZ_URL:?set POSTIZ_URL to your Postiz address, e.g. https://yourname.duckdns.org}"
API="${POSTIZ_URL%/}/api/public/v1"
KEY="${POSTIZ_API_KEY:-dummy}"
UA="DocBot/1.0 (educational video research)"
call() { curl -sS --fail-with-body -A "$UA" -H "Authorization: $KEY" "$@"; }
upload() { call -X POST "$API/upload" -F "file=@$1" | tee /dev/stderr | jq -c '{id, path}'; }

case "${1:-}" in
channels)
  call "$API/integrations" | jq -r '.[] | [.id, .identifier, .name, (if .disabled then "DISABLED" else "ok" end)] | @tsv' ;;
schedule)
  VIDEO=$2; TITLE=$3; DESC=$4; DATE=$5; VIS=${6:-public}; THUMB=${7:-}; TAGS=${8:-}; CH=${9:-}
  [ -f "$DESC" ] && DESC=$(cat "$DESC")
  [ ${#TITLE} -ge 2 ] && [ ${#TITLE} -le 100 ] || { echo "title must be 2-100 characters"; exit 1; }
  if [ -z "$CH" ]; then
    CH=$(call "$API/integrations" | jq -r '[.[] | select(.identifier=="youtube" and (.disabled|not))] | if length==1 then .[0].id else empty end')
    [ -n "$CH" ] || { echo "pass the YouTube channel id (see: channels)"; exit 1; }
  fi
  echo "uploading video..." >&2; V=$(upload "$VIDEO")
  T=null; [ -n "$THUMB" ] && { echo "uploading thumbnail..." >&2; T=$(upload "$THUMB"); }
  TAGJ=$(jq -cn --arg t "$TAGS" '$t | split(",") | map(gsub("^\\s+|\\s+$";"")) | map(select(length>0)) | map({value:., label:.})')
  BODY=$(jq -n --arg ch "$CH" --arg desc "$DESC" --arg title "$TITLE" --arg vis "$VIS" --arg date "$DATE" \
    --argjson v "$V" --argjson t "$T" --argjson tags "$TAGJ" '{
      type: (if $date=="now" then "now" else "schedule" end),
      date: (if $date=="now" then (now|strftime("%Y-%m-%dT%H:%M:%S.000Z")) else $date end),
      shortLink: false, tags: [],
      posts: [{ integration: {id: $ch}, value: [{content: $desc, image: [$v]}],
        settings: ({__type: "youtube", title: $title, type: $vis, selfDeclaredMadeForKids: "no", tags: $tags}
                   + (if $t then {thumbnail: $t} else {} end)) }] }')
  echo "$BODY" | jq '.posts[0].value[0].content |= .[0:80]' >&2
  call -X POST "$API/posts" -H "Content-Type: application/json" -d "$BODY" | jq . ;;
*) sed -n 2,5p "$0"; exit 1 ;;
esac
