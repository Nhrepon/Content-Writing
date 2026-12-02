#!/usr/bin/env python3
"""IMAP reply/bounce detection — mark responders so they're never re-pitched.

Run daily before `outreach.py build`. Connects to mail.smartlifehubs.com:995,
scans INBOX, matches senders against outreach_state.json, marks replied/bounced,
and detects 'stop' / 'unsubscribe' requests.
"""
import email
import imaplib
import json
import os
import re
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "outreach_state.json")
CONFIG = os.path.join(HERE, "wp_config.json")

STOP_WORDS = re.compile(r"\b(stop|unsubscribe|remove me|opt out|don'?t contact)\b", re.I)
BOUNCE_FROM = re.compile(r"(mailer-daemon|postmaster|no-?reply)", re.I)


def load_state():
    s = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    s.setdefault("sent", {})
    s.setdefault("suppressed", {})
    s.setdefault("replied", {})
    s.setdefault("bounced", {})
    return s


def main():
    state = load_state()
    cfg = json.load(open(CONFIG, encoding="utf-8"))[1]
    host = cfg["server"].replace("https://", "").split(":")[0]
    port = int(cfg["imap"])

    try:
        # port 995 is a decoy: this server answers plain IMAP on 995 and SSL on 993
        M = imaplib.IMAP4_SSL(host, 993, timeout=30)
        M.login(cfg["email"], cfg["password"])
    except Exception as e:
        print(f"IMAP login failed: {type(e).__name__}: {e}")
        return

    M.select("INBOX")
    typ, data = M.search(None, "ALL")
    ids = data[0].split()
    print(f"INBOX messages: {len(ids)}")

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    new_reply = new_bounce = new_stop = 0

    for i in ids[-400:]:
        typ, raw = M.fetch(i, "(RFC822)")
        if typ != "OK" or not raw or not raw[0]:
            continue
        try:
            msg = email.message_from_bytes(raw[0][1])
        except Exception:
            continue
        frm = email.utils.parseaddr(msg.get("From", ""))[1].lower()
        if not frm:
            continue

        if BOUNCE_FROM.search(frm) or "undelivered" in (msg.get("Subject", "").lower()):
            body = _body(msg)
            for e in state["sent"]:
                if e in body and e not in state["bounced"]:
                    state["bounced"][e] = today
                    new_bounce += 1
            continue

        if frm in state["sent"] and frm not in state["replied"]:
            state["replied"][frm] = today
            new_reply += 1
            body = _body(msg)
            if STOP_WORDS.search(body):
                state["suppressed"][frm] = "opt-out request"
                new_stop += 1
                print(f"  opt-out: {frm}")
            else:
                print(f"  reply:   {frm}")

    M.logout()
    json.dump(state, open(STATE, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"\nnew replies: {new_reply} | bounces: {new_bounce} | opt-outs: {new_stop}")
    print(f"suppression list now: {len(state['suppressed']) + len(state['bounced'])}")


def _body(msg):
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                try:
                    return part.get_payload(decode=True).decode("utf-8", "ignore")
                except Exception:
                    pass
        return ""
    try:
        return msg.get_payload(decode=True).decode("utf-8", "ignore")
    except Exception:
        return ""


if __name__ == "__main__":
    main()
