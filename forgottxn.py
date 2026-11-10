#!/usr/bin/env python3
"""forgottxn - find accounts tied to YOUR email so you can delete the ones you forgot.

Sources: Have I Been Pwned (breaches => sites you had accounts on, needs HIBP_API_KEY),
Gravatar (public profile), JustDeleteMe (how to delete). Stdlib only. Honors HTTPS_PROXY.
Use on addresses you own.
"""
import hashlib, json, os, sys, urllib.error, urllib.parse, urllib.request

UA = {"User-Agent": "forgottxn/1.0"}
JDM = "https://raw.githubusercontent.com/jdm-contrib/jdm/master/_data/sites.json"

MANUAL = """\
NAME
    forgottxn - find (and learn how to delete) your forgotten online accounts

SYNOPSIS
    forgottxn.py EMAIL [--no-logo]
    forgottxn.py --help | -h | man
    forgottxn.py --selftest

DESCRIPTION
    Looks up an email address you own and reports:
      Gravatar    public profile and accounts linked to it
      Breaches    every Have I Been Pwned breach containing the address, i.e.
                  sites you probably have (or had) an account on, with a
                  JustDeleteMe link and difficulty rating when one exists

COMMANDS
    EMAIL         run the audit on EMAIL
    --no-logo     skip the ASCII banner (handy for scripts)
    --help, -h    show this manual
    man           same as --help
    --selftest    run the built-in check and print "ok"

ENVIRONMENT
    HIBP_API_KEY  required for the breach section (https://haveibeenpwned.com/API/Key).
                  Without it only Gravatar is checked.
    HTTPS_PROXY   standard proxy variable, honored for all requests

EXAMPLES
    export HIBP_API_KEY=xxxxxxxx
    ./forgottxn.py me@example.com
    ./forgottxn.py me@example.com --no-logo > report.txt

EXIT STATUS
    0 success, non-zero on bad usage or a network/API error

NOTES
    Only sites present in a breach (or on Gravatar) are found. Accounts on sites
    that were never breached will not show up. Use only on addresses you own.
"""

G = {  # figlet "standard" glyphs, 6 rows each, padded to equal width per letter
    "f": [r"  __ ", r" / _|", r"| |_ ", r"|  _|", r"|_|  ", r"     "],
    "o": [r"       ", r"  ___  ", r" / _ \ ", r"| (_) |", r" \___/ ", r"       "],
    "r": [r"      ", r" _ __ ", r"| '__|", r"| |   ", r"|_|   ", r"      "],
    "g": [r"       ", r"  __ _ ", r" / _` |", r"| (_| |", r" \__, |", r" |___/ "],
    "t": [r" _   ", r"| |_ ", r"| __|", r"| |_ ", r" \__|", r"     "],
    "x": [r"       ", r"__  __ ", r"\ \/ / ", r" >  <  ", r"/_/\_\ ", r"       "],
    "n": [r"       ", r" _ __  ", r"| '_ \ ", r"| | | |", r"|_| |_|", r"       "],
}
TOMB = [
    r"    _____________    ",
    r"   /             \   ",
    r"  /     R.I.P     \  ",
    r" |                 | ",
    r" |    forgottxn    | ",
    r" |                 | ",
    r" |                 | ",
    r" |                 | ",
]
HAND = [
    r" _  _  _  _ ",
    r"| || || || |",
    r"| || || || |",
    r" \_\||||/_/ ",
    r"  \      /  ",
    r"   |    |   ",
]
BLOOD = {(1, 2): ":", (2, 5): "|", (3, 8): ".", (4, 3): ",", (5, 7): "'", (1, 10): "."}
GREEN, GREY, RED = "\033[32m", "\033[90m", "\033[31m"


def banner():
    W, H = 80, 11
    cv = [[(" ", "")] * W for _ in range(H)]

    def put(r, c, ch, col):
        if ch != " " and 0 <= r < H and 0 <= c < W:
            cv[r][c] = (ch, col)

    word = ["".join(G[ch][i] for ch in "forgottxn") for i in range(6)]
    for i, row in enumerate(word):
        for j, ch in enumerate(row):
            put(i + 1, 1 + j, ch, GREEN)
    for i, row in enumerate(TOMB):
        for j, ch in enumerate(row):
            put(i, 58 + j, ch, GREY)
    for i, row in enumerate(HAND):
        for j, ch in enumerate(row):
            if ch == " " and 0 < i < 4 and 0 < j < 10:  # palm is opaque over the stone
                cv[5 + i][62 + j] = (" ", "")
            put(5 + i, 62 + j, ch, GREEN)
    for (i, j), ch in BLOOD.items():
        cv[5 + i][62 + j] = (ch, RED)
    for j in range(2, W - 2):
        put(10, j, "~" if j % 3 else "^", GREY)
    color = sys.stdout.isatty()
    for row in cv:
        print("".join((col + ch + "\033[0m") if col and color else ch for ch, col in row).rstrip())
    print("   find it. delete it. forget it.\n")


def get(url, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def hibp(email, key):
    q = urllib.parse.quote(email)
    return get(f"https://haveibeenpwned.com/api/v3/breachedaccount/{q}?truncateResponse=false",
               {"hibp-api-key": key}) or []


def gravatar(email):
    h = hashlib.md5(email.strip().lower().encode()).hexdigest()
    d = get(f"https://www.gravatar.com/{h}.json")
    return d["entry"][0] if d else None


def match_delete(domain, sites):
    """JustDeleteMe entry for a breach domain, or None."""
    domain = domain.lower().removeprefix("www.")
    for s in sites:
        d = s.get("domains", [])
        if domain in d or any(domain.endswith("." + x) for x in d):
            return s
    return None


def main(email, logo=True):
    if logo:
        banner()
    print(f"Auditing {email} (only run this on addresses you own)\n")
    g = gravatar(email)
    print("== Gravatar ==")
    if g:
        print(f"  name: {g.get('displayName')}  profile: {g.get('profileUrl')}")
        for a in g.get("accounts", []):
            print(f"  linked: {a.get('shortname')}  {a.get('url')}")
    else:
        print("  none")

    print("\n== Breaches (sites you likely have/had an account on) ==")
    key = os.environ.get("HIBP_API_KEY")
    if not key:
        print("  skipped: set HIBP_API_KEY (https://haveibeenpwned.com/API/Key)")
        return
    sites = get(JDM) or []
    breaches = hibp(email, key)
    for b in sorted(breaches, key=lambda b: b["BreachDate"]):
        dom = b.get("Domain") or ""
        s = match_delete(dom, sites) if dom else None
        print(f"  {b['BreachDate']}  {b['Title']} ({dom or 'n/a'})  leaked: {', '.join(b['DataClasses'][:5])}")
        if s:
            print(f"      delete [{s.get('difficulty', '?')}]: {s.get('url')}")
    print(f"\n{len(breaches)} breach(es). Change reused passwords, then delete what you no longer use.")


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] in ("--help", "-h", "man"):
        print(MANUAL)
    elif args == ["--selftest"]:
        s = [{"domains": ["adobe.com"], "url": "u"}]
        assert match_delete("www.adobe.com", s) and match_delete("x.adobe.com", s)
        assert not match_delete("notadobe.com", s)
        assert len({len(r) for r in ["".join(G[c][i] for c in "forgottxn") for i in range(6)]}) == 1
        print("ok")
    elif "@" in args[0]:
        main(args[0], logo="--no-logo" not in args[1:])
    else:
        sys.exit("usage: forgottxn.py EMAIL [--no-logo] | --help   (env: HIBP_API_KEY)")
