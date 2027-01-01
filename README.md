<p align="center">
  <img src="https://enrzh.github.io/hAiity/screenshots/icon.png" width="96" alt="hAiity icon">
</p>

# hAiity

hAiity is an iPhone habit tracker that fills a square on a yearly chart each time you check in.

[Website](https://enrzh.github.io/hAiity/) · [Website in German](https://enrzh.github.io/hAiity/de/) · [aiity.de](https://aiity.de/)

<p align="center">
  <img src="https://enrzh.github.io/hAiity/screenshots/habits.png" width="31%" alt="Habits and their daily check-ins in light mode">
  <img src="https://enrzh.github.io/hAiity/screenshots/statistics.png" width="31%" alt="Statistics showing progress on example habits">
  <img src="https://enrzh.github.io/hAiity/screenshots/habits-dark-new.png" width="31%" alt="Habit charts in dark mode">
</p>

## Availability

> **Development has stopped.** The app is unavailable on the App Store.
> This repository contains only the website, screenshots and privacy policies.
> The app is not open source.

The screenshots show build 276 with sample habits. They were captured on
October 7, 2026, in a dedicated simulator.

## Check in. Paint a square.

Read a little, take a walk, make time for what matters. Each check-in fills a
cell in your habit's contribution graph. Small actions become a visible
pattern over time.

- **Your kind of habit:** check-off, quantity, checklist and avoidance habits,
  with reminders alongside them.
- **Your schedule:** weekdays, intervals and rules within a month. Days that
  aren't due don't break a streak. Backfill a past day when you need to.
- **Today and the bigger picture:** a progress summary, contribution graphs,
  streaks and full statistics with Pro.
- **At home on iPhone:** widgets, Siri, Control Center, color palettes, app
  icons, light/dark appearances, Dynamic Type, VoiceOver and Reduce Motion.
- **17 interface languages**, including German and English.

## Your routine belongs to you

Habits live locally on your iPhone. When the device is signed into iCloud,
hAiity mirrors them into **your own private CloudKit database**. Offline
tracking remains available.

No hAiity account, analytics, advertising or developer-operated sync server.
Check-ins merge rather than replace one another. JSON export and import give
you another way to keep your data; imports merge instead of overwriting it.
Optional Apple Reminders and read-only GitHub integrations are yours to enable.

[English privacy policy](https://enrzh.github.io/hAiity/en/privacy.html) ·
[Datenschutzerklärung](https://enrzh.github.io/hAiity/privacy.html)

## Free and Pro

Free includes up to **three active habits**, every habit kind, contribution
graphs, streaks, widgets, Siri, reminders, built-in palettes, app icons and JSON
export. Archived habits do not count toward the limit.

hAiity Pro unlocks unlimited habits, custom colors, the calendar mirror and full
statistics. It is designed as a **one-time purchase**, with no subscription.

## About this repository

This archive contains plain HTML and CSS. No framework,
build step, tracking scripts or external fonts. Preview locally with
`python3 -m http.server 8080`.

Run `./scripts/verify.sh` before committing; the project rules are in
[LEITPLANKEN.md](LEITPLANKEN.md) (German).

Keep requirements, availability and free/Pro boundaries aligned with the app.
Preserve the privacy-policy URLs. See [screenshot provenance and capture
instructions](screenshots/README.md) before updating the images.

Part of [aiity](https://aiity.de) · [Syllivra for Mac](https://enrzh.github.io/sAiity/)
