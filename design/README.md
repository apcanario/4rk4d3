# design/

The design stage works here. `<toolkit>` is a clone of `apcanario/toolkit` at the tag in `package.json`; its `design/README.md` has the full rules.

1. A look from a short file: `python3 <toolkit>/design/new-system.py design/look.toml --into design/directions --letter A` (and B, C).
2. Three looks as pictures: `python3 <toolkit>/design/directions.py design/directions` (needs `directions.toml` and three screens).
3. The winner: `python3 <toolkit>/design/lock.py design/directions/out <A|B|C> --repo .`
4. After the lock: copy `design/tokens.css`, `fonts.css` and `fonts/` into the app's page folder (`www/` in a new product), link them in `index.html`, and add the check of `toolkit/design/README.md` part 3.

This file is from the template. The other files here are yours.
