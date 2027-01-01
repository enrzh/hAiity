# Leitplanken für die hAiity-Website

Gilt für alle, die an diesem Repo arbeiten, Menschen und Agents.

## Ziel

Archivseite für hAiity, eine vorerst eingestellte iPhone-App. Sie zeigt, was die App konnte, und hält die Datenschutzerklärungen erreichbar.

## Architektur

- **Statisch, ohne Build-Schritt.** HTML und CSS werden so ausgeliefert, wie sie im Repo liegen. Kein Framework, kein JavaScript.
- **Alles hier ist öffentlich.** GitHub Pages liefert das ganze Repo aus, auch Tests und diese Datei.
- **Vier Seiten:** `/` und `/de/` (Startseiten, gestaltet in `site.css`), `/privacy.html` (deutsch) und `/en/privacy.html` (englisch), beide mit eigenem Stil in der Datei.
- **Zwei Sprachen:** Änderungen immer in beiden Fassungen. Links bleiben in der Sprache der Seite.
- **Bilder:** Herkunft und Aufnahme stehen in [screenshots/README.md](screenshots/README.md).

## Prüfen

- `./scripts/verify.sh` muss am fertigen, sauberen Commit mit Exit 0 enden.
- Es prüft Syntax, Seitenaufbau, Meta-Angaben, interne Links, Kontaktregel und 32 Layouts in Chromium (4 Seiten, 320 bis 1440 px).
- Es braucht Git, Python 3, Playwright und Chromium. Fehlt Playwright, lädt `uv` es beim ersten Lauf. Andere Pfade über `PYTHON` und `CHROMIUM` angeben.
- **Nicht enthalten:** ob externe Links erreichbar sind. Bei Änderungen daran von Hand prüfen.
- Bestehende Tests nicht löschen, überspringen oder abschwächen.

## No-Gos

- **Kontakt:** Auf öffentlichen Seiten nie Enricos persönliche Mailadresse, auch nicht verschleiert, in Kommentaren, Tests oder Bild-Metadaten. Immer nur `support@aiity.de`.
- **Datenschutz:** kein Tracking, keine Cookies, keine fremden Skripte, Schriften oder Bilder. Die Datenschutzerklärungen sagen das zu.
- **Adressen der Datenschutzerklärungen nicht ändern.** Inhalt und Stand nur mit Enricos Ja.
- **Status nicht verwischen:** Die App ist eingestellt und nicht im App Store. Keine Download- oder Kaufaufrufe.
- **Für alle bedienbar:** Tastatur, sichtbarer Fokus, hell und dunkel, „Bewegung reduzieren“, ab 320 px Breite.
- **Keine Zugangsdaten, privaten Daten oder lokalen Pfade** in Dateien, Bildern oder Commits.
- **Kein Push, Merge oder Deploy** ohne Enricos Ja für genau diesen Stand.
