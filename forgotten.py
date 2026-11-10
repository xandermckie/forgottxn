#!/usr/bin/env python3
"""Find accounts tied to YOUR email so you can delete the ones you forgot.

Sources: Have I Been Pwned (breaches => sites you had accounts on, needs a free-ish
API key in HIBP_API_KEY), Gravatar (public profile), JustDeleteMe (how to delete).
Stdlib only. Honors HTTPS_PROXY. Use on addresses you own.
"""
import hashlib, json, os, sys, urllib.error, urllib.parse, urllib.request

UA = {"User-Agent": "forgotten-accounts/1.0"}
JDM = "https://raw.githubusercontent.com/jdm-contrib/jdm/master/_data/sites.json"


LOGO = r"""
   __                       _   _
  / _| ___  _ __ __ _  ___ | |_| |_ ___ _ __
 | |_ / _ \| '__/ _` |/ _ \| __| __/ _ \ '_ \
 |  _| (_) | | | (_| | (_) | |_| ||  __/ | | |
 |_|  \___/|_|  \__, |\___/ \__|\__\___|_| |_|
                |___/        a c c o u n t s
          find it. delete it. forget it.
"""


def banner():
    c = sys.stdout.isatty()
    print(("[36m" + LOGO + "[0m") if c else LOGO)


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


def main(email):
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
    if len(sys.argv) == 2 and sys.argv[1] == "--selftest":
        s = [{"domains": ["adobe.com"], "url": "u"}]
        assert match_delete("www.adobe.com", s) and match_delete("x.adobe.com", s)
        assert not match_delete("notadobe.com", s)
        print("ok")
    elif len(sys.argv) == 2 and "@" in sys.argv[1]:
        main(sys.argv[1])
    else:
        sys.exit("usage: forgotten.py you@example.com   (env: HIBP_API_KEY)")
