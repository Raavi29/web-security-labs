# xss-lab (intentionally vulnerable — localhost only)

A tiny Flask app for practising the Ethical Hacking web tasks (19–22). It is
deliberately insecure. Never deploy it or expose it past 127.0.0.1.

## Run
```
pip install -r requirements.txt
python app.py
# open http://127.0.0.1:5000
```

## What to try
- **Reflected XSS** `/search?q=<script>alert('Reflected XSS')</script>`
- **Stored XSS** post `<script>alert(document.cookie)</script>` in /comments
- **CSRF** open `csrf.html` while /profile is loaded — the email changes itself
- **LFI** `/page?name=../../../../etc/passwd`

## How each one would be fixed (the point of the exercise)
- XSS: escape output (don't use `|safe`), set a Content-Security-Policy.
- CSRF: require a per-session CSRF token on every state-changing POST.
- LFI: whitelist allowed page names; never build a path from raw user input.
