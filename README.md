# forgotten-accounts

Linux CLI (Python, stdlib only) to audit **your own** email: find old accounts and how to delete them.

    export HIBP_API_KEY=...      # https://haveibeenpwned.com/API/Key
    python3 forgotten.py you@example.com

Sources: Have I Been Pwned breaches, Gravatar public profile, JustDeleteMe deletion links.
Not included: probing signup/reset forms on other sites (brittle, can email you reset links).
