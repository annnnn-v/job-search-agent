#!/usr/bin/env python3
"""Calculates active and total minutes for one application from the Claude Code session log.

  python3 scripts/active-time.py                 current session, last /apply to the last message
  python3 scripts/active-time.py --from 3 --to 9 other first and last message
  python3 scripts/active-time.py --skip 5,6      leave out messages about other topics
  python3 scripts/active-time.py --away 7,8:20   7 = away for the whole gap, 8 = away for 20 minutes
  python3 scripts/active-time.py --session A,B   other session, or several for one application

Active = from the end of each reply to the user's next message, answer or plan decision.
Total  = the same period including the time the agent worked.
It only reads the log on this computer and changes nothing.
"""
import argparse, glob, json, os, re, sys
from datetime import datetime

LONG_GAP = 15  # minutes
WAITS_FOR_USER = {"AskUserQuestion": "(answered a question)", "ExitPlanMode": "(approved or rejected a plan)"}


def stop(text):
    sys.exit("STOPPED: " + text + '\nWrite "not recorded" if the times cannot be read.')


def seconds(entry):
    return datetime.fromisoformat(entry["timestamp"].replace("Z", "+00:00")).timestamp()


def text_of(content):
    if isinstance(content, str):
        return content
    return " ".join(b.get("text", "") for b in content or [] if isinstance(b, dict))


def read(session):
    root = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    files = glob.glob(os.path.join(root, "projects", "*", session + ".jsonl"))
    if len(files) != 1:
        stop("no session log found for " + session)
    with open(files[0], encoding="utf-8") as log:
        for line in log:
            try:
                entry = json.loads(line)
            except ValueError:
                continue  # last line may still be being written
            if entry.get("type") in ("user", "assistant") and entry.get("timestamp") and not entry.get("isSidechain"):
                yield entry


def events(entries):
    """Returns (time, kind, text); kind is message, answer or reply_end."""
    questions, found = {}, {}
    for e in entries:
        when, content = seconds(e), (e.get("message") or {}).get("content")
        blocks = content if isinstance(content, list) else []
        if e["type"] == "assistant":
            for b in blocks:
                if b.get("type") == "tool_use" and b.get("name") in WAITS_FOR_USER:
                    questions[b["id"]] = WAITS_FOR_USER[b["name"]]
                    found[(when, "reply_end")] = ""
            if (e["message"].get("stop_reason")) == "end_turn":
                found[(when, "reply_end")] = ""
            continue
        for b in blocks:
            if b.get("type") == "tool_result" and b.get("tool_use_id") in questions:
                found[(when, "answer")] = questions[b["tool_use_id"]]
        text = text_of(content)
        if text.startswith("[Request interrupted"):
            found[(when, "reply_end")] = ""
        elif (e.get("origin") or {}).get("kind") == "human":
            text = re.sub(r"<system-reminder>.*?</system-reminder>", " ", text, flags=re.S)
            found[((e.get("sentAtMs") or when * 1000) / 1000, "message")] = text
    return sorted((when, kind, text) for (when, kind), text in found.items())


def messages(all_events):
    """One item per user message: wait = agent working, gap = user active before sending it."""
    result, previous, reply_end = [], None, None
    for when, kind, text in all_events:
        if kind == "reply_end":
            reply_end = when
            continue
        done = reply_end if previous is not None and reply_end is not None and reply_end >= previous else when
        result.append({"time": when, "text": text,
                       "wait": 0 if previous is None else done - previous, "gap": when - done})
        previous = when
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--session", default=os.environ.get("CLAUDE_CODE_SESSION_ID", ""))
    p.add_argument("--from", dest="first", type=int)
    p.add_argument("--to", dest="last", type=int)
    p.add_argument("--skip", default="")
    p.add_argument("--away", default="")
    a = p.parse_args()
    if not a.session:
        stop("no session ID.")
    entries = [e for s in a.session.split(",") for e in read(s.strip())]
    items = messages(events(entries))
    if not items:
        stop("no user messages found.")
    starts = [i for i, m in enumerate(items, 1)
              if "<command-name>/apply</command-name>" in m["text"] or m["text"].lstrip().startswith("/apply")]
    last = a.last or len(items)
    first = a.first or next((i for i in reversed(starts) if i <= last), None)
    if first is None:
        stop("no /apply found. Use --from with a message number, or --session with the earlier session too.\n"
             + "\n".join("%d  %s" % (i, " ".join(m["text"].split())[:70]) for i, m in enumerate(items, 1)))
    if not 1 <= first <= last <= len(items):
        stop("message numbers must be between 1 and %d." % len(items))
    try:
        skip = {int(n) for n in a.skip.split(",") if n.strip()}
        away = {int(n.split(":")[0]): float(n.split(":")[1]) * 60 if ":" in n else None
                for n in a.away.split(",") if n.strip()}
    except ValueError:
        stop("--skip needs numbers like 5,6 and --away numbers like 7 or 8:20.")
    wrong = [n for n in skip | set(away) if not first < n <= last]
    if wrong:
        stop("these numbers are not between the first and last message: %s" % wrong)

    active = total = 0.0
    long_gaps = []
    print(" No  Sent         Agent  You    Message")
    for i in range(first, last + 1):
        m = items[i - 1]
        wait, gap, note = m["wait"], m["gap"], ""
        if i == first:
            wait = gap = 0
        shown = (wait, gap)
        if i in away:
            gap -= gap if away[i] is None else min(gap, max(0, away[i]))
            note = " [break removed]"
        elif gap > LONG_GAP * 60 and i not in skip:
            long_gaps.append(i)
            note = " [long gap]"
        if i in skip:
            gap, note = 0, " [other topic]"
        if i - 1 in skip:
            wait = 0  # the agent was working on the other topic
        active += gap
        total += wait + gap
        print("%3d  %s  %5.1f  %5.1f  %s%s" % (i, datetime.fromtimestamp(m["time"]).strftime("%d %b %H:%M"),
              shown[0] / 60, shown[1] / 60, " ".join(re.sub(r"<[^>]+>", " ", m["text"]).split())[:60], note))
    print("\nActive minutes: %d\nTotal minutes: %d" % (round(active / 60), round(total / 60)))
    if long_gaps:
        print("Gaps over %d minutes before message %s: ask the user once whether they were working."
              % (LONG_GAP, ", ".join(map(str, long_gaps))))


if __name__ == "__main__":
    main()
