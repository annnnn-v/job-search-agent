#!/bin/bash
# Searches everything Git would publish for personal data, then commits and pushes.
#
#   scripts/safe-push.sh --check      only check, change nothing
#   scripts/safe-push.sh "message"    check, commit all changes and push
#
# If something looks personal or cannot be checked, it stops before committing.
# It never force-pushes. It only finds listed words, email addresses, phone
# numbers and common key formats, so read your changes yourself as well.

GREP=/usr/bin/grep
[ -x "$GREP" ] || GREP=$(command -v grep)
PRIVATE_FILES='^(profile\.md|personal-words\.txt|application-tracker\.md|kpi-log\.md|0[1-9]-[^/]*/|archive/|\.claude/hooks/|\.claude/settings\.local\.json)'

stop() { echo "STOPPED: $1"; echo "Nothing was committed or pushed."; exit 1; }

message="$1"
[ -n "$message" ] || stop "give a commit message, or use --check."

cd "$(dirname "$0")/.." || stop "cannot open the project folder."
branch=$(git symbolic-ref --short -q HEAD) || stop "this is not a Git branch."
[ -s personal-words.txt ] || stop "personal-words.txt is missing. Copy scripts/personal-words.example.txt and fill it in."
! $GREP -qiE "sampleperson|alexsample|Bluebird Logistics|Oakline Consulting|Project Lighthouse" personal-words.txt || stop "personal-words.txt still has example entries. Replace them with your own."

tmp=$(mktemp -d) || stop "could not create a temporary folder."
trap 'rm -rf "$tmp"' EXIT

# 1. Personal words: your list plus every company you applied to.
$GREP -vE '^[[:space:]]*(#|$)' personal-words.txt > "$tmp/patterns"
[ -s "$tmp/patterns" ] || stop "personal-words.txt has no entries."
[ -s application-tracker.md ] || echo "Note: no tracker found, so its company names cannot be checked."
{
  [ -s application-tracker.md ] &&
    awk -F'|' '/^\| *[0-9][0-9][0-9][0-9]-/ { gsub(/^ +| +$/, "", $3); print $3 }' application-tracker.md
  for folder in 03-applications/*/; do
    [ -d "$folder" ] || continue
    company=$(basename "$folder"); company="${company%%_*}"
    echo "$company"
    echo "$company" | tr '-' ' '
  done
} | awk 'length($0) > 1' | sort -u |
  sed -e 's/[][\.*^$()+?{}|/]/\\&/g' -e 's/^/(^|[^[:alnum:]])/' -e 's/$/([^[:alnum:]]|$)/' >> "$tmp/patterns"

# 2. Everything that would become public: files, file names, commits and author.
git ls-files -co --exclude-standard > "$tmp/files"
[ -s "$tmp/files" ] || stop "no files found."
blocked=$($GREP -E "$PRIVATE_FILES" "$tmp/files")
[ -z "$blocked" ] || stop "private files would become public: $blocked"

if git rev-parse -q --verify "origin/$branch" > /dev/null; then unpushed="origin/$branch..HEAD"; else unpushed="HEAD"; fi
{
  echo "commit message: $message"
  echo "commit author: $(git config user.name) <$(git config user.email)>"
  sed 's/^/file name: /' "$tmp/files"
  while IFS= read -r file; do
    [ -f "$file" ] && $GREP -naH '' "$file"
  done < "$tmp/files"
  git log "$unpushed" -p --format='commit %h by %an <%ae>: %B' 2>/dev/null | sed 's/^/unpushed: /'
} > "$tmp/content"

# 3. Search. grep returns 1 for "nothing found"; anything higher is an error.
$GREP -aEi -f "$tmp/patterns" "$tmp/content" > "$tmp/hits"
[ $? -le 1 ] || stop "the word search failed. Check the patterns in personal-words.txt."

$GREP -aoE '[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]+' "$tmp/content" | sort -u |
  $GREP -vE '@example\.com$|@users\.noreply\.github\.com$|^noreply@' | sed 's/^/email address: /' >> "$tmp/hits"
$GREP -aoE '\+[0-9][0-9 ()/-]{7,}[0-9]' "$tmp/content" | sort -u |
  $GREP -vE '^\+[0-9]{2}[ 0]+$' | sed 's/^/phone number: /' >> "$tmp/hits"
$GREP -aE 'gh[pousr]_[A-Za-z0-9]{20,}|github_pat[_]|sk-[A-Za-z0-9_-]{20,}|BEGIN [A-Z ]*PRIVATE KEY' "$tmp/content" |
  sed 's/^/possible key: /' >> "$tmp/hits"

if [ -s "$tmp/hits" ]; then
  echo "Possible personal data:"
  cut -c1-240 "$tmp/hits" | sort -u | head -20
  stop "remove these first."
fi
echo "Personal data check: clean ($(wc -l < "$tmp/files" | tr -d ' ') files)."
[ "$message" = "--check" ] && exit 0

# 4. Commit and push.
git add -A || exit 1
git diff --cached --quiet || git commit -q -m "$message" || exit 1
git push -q -u origin "$branch" || { echo "Saved on this computer, but the push failed."; exit 1; }
echo "Pushed: $(git log -1 --format='%h %s')"
