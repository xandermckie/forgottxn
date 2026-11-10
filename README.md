# forgottxn

Linux CLI (Python 3, stdlib only) that audits **your own** email for forgotten accounts and tells you how to delete them.

    export HIBP_API_KEY=...      # https://haveibeenpwned.com/API/Key
    python3 forgottxn.py you@example.com

## Manual

(also available via `python3 forgottxn.py --help`)

```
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

```
