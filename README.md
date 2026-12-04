# 🌊 Courant - Cozy reminders for developers

<p align="center">
    <picture>
        <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/BryanBradfo/courant/main/docs/assets/courant_wave_dark.png">
        <img src="https://raw.githubusercontent.com/BryanBradfo/courant/main/docs/assets/courant_wave_light.png" alt="Courant" width="260">
    </picture>
</p>

<p align="center">
  <strong>Drink water. Rest your eyes. Stretch.</strong>
</p>

<p align="center">
  <a href="https://github.com/BryanBradfo/courant/actions/workflows/ci.yml?query=branch%3Amain"><img src="https://img.shields.io/github/actions/workflow/status/BryanBradfo/courant/ci.yml?branch=main&style=for-the-badge" alt="CI status"></a>
  <a href="https://pypi.org/project/courant/"><img src="https://img.shields.io/pypi/v/courant?style=for-the-badge" alt="PyPI"></a>
  <a href="https://github.com/BryanBradfo/courant/releases"><img src="https://img.shields.io/github/v/release/BryanBradfo/courant?include_prereleases&style=for-the-badge" alt="GitHub release"></a>
  <a href="https://courant.bryanbradfo.me"><img src="https://img.shields.io/badge/Website-courant.bryanbradfo.me-7a4a8f?style=for-the-badge" alt="Website"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge" alt="MIT License"></a>
</p>

Linux desktop app that fires customizable system notifications, tracks your daily progress, and serves a small web UI on `localhost:8765` for CRUD and stats. The UI features a full-screen ambient scene (ocean depth, rain, sunset, forest, or night sky) with a glassmorphism panel on top. The product name "Courant" means *current* / *flow* in French — the gentle stream that nudges you toward healthier breaks.

## Status

- ✅ Phase 1 — Core CLI + desktop notifications working end-to-end
- ✅ Phase 2 — Functional web UI (FastAPI + HTMX)
- ✅ Phase 3 — Cozy aesthetic with ambient scenes (ocean, rain, sunset, forest, night)
- ✅ Phase 4 — systemd integration + PyPI publish + ambient audio

## Quick start

```bash
pipx install courant
courant install-scenes        # ~10 MB of ambient videos
courant install-audio         # ~2 MB of ambient sounds (optional)
courant install               # creates a systemd user service (auto-starts at login)
```

The web UI is at <http://localhost:8765>.

## Manual / dev install

```bash
git clone https://github.com/BryanBradfo/courant
cd courant
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
courant install-scenes

courant start    # foreground daemon
courant status   # (in another terminal) see configured reminders
# Ctrl+C in the daemon terminal to stop
```

On first launch, three default reminders are seeded:

| Reminder | Interval | Tracking |
|---|---|---|
| Drink water | 45 min | Yes (8 glasses/day goal) |
| Eye break (20-20-20) | 20 min | No |
| Stretch | 90 min | No |

All reminders fire only between 09:00–18:00 on weekdays by default. You can customize all of this from the web UI at <http://localhost:8765/reminders> while the daemon is running, or directly in the SQLite database at `~/.local/share/courant/courant.db`.

## Installing the ambient scenes

Courant uses 6 looping background videos (~10 MB total, re-encoded from larger originals) for the cozy aesthetic. They are not bundled in the repo — fetch them with :

    courant install-scenes

Progress is shown per scene. Files land in `~/.local/share/courant/videos/`. If some downloads fail, re-run the command — it skips already-installed scenes.

Until you install them, you'll see a fallback gradient background.

## Usage

After `courant start`, point your browser at <http://localhost:8765> :

- **Dashboard** — see each reminder's daily progress and click `+1` to log a hit
- **Reminders** — create / edit / disable / delete reminders
- **Stats** — daily progress per reminder
- **Settings** — global preferences (e.g. snooze duration)

Notifications fire on the desktop via D-Bus as configured. Clicking a notification action ("+1 glass" or "Snooze 10 min") records an event in the same database the web UI reads from — both views stay in sync.

## Scenes

Courant ships with 5 ambient scenes you can choose from in Settings :

| Scene | Vibe |
|---|---|
| Ocean depth | Bubbles rising through a deep-blue gradient |
| Rainy window | Diagonal rain streaks on a gray-blue sky with a warm glow indoors |
| Sunset beach | Orange-violet sky with animated waves |
| Forest stream | Autumn leaves falling through green god-rays |
| Calm night | Twinkling stars and a moon glow |

Want to add your own ? See [`docs/ADDING_A_SCENE.md`](docs/ADDING_A_SCENE.md).

## Tests

```bash
pytest -v
```

Currently 84 tests covering models, SQLite repository, business logic, scheduler integration, the FastAPI web UI, and CLI smoke tests (including a subprocess test that verifies the daemon actually serves HTTP).

## Roadmap

This is a phased build. See [`docs/superpowers/specs/`](docs/superpowers/specs/) for the design spec (currently in French, English translation welcome) and [`docs/superpowers/plans/`](docs/superpowers/plans/) for phase-by-phase implementation plans.

Contributions are welcome — especially:

- **Translations** of user-facing strings and design docs
- **New ambient scenes** (each scene is a self-contained Canvas module — see [`docs/ADDING_A_SCENE.md`](docs/ADDING_A_SCENE.md))
- **Bug reports** from running on non-GNOME desktops (Plasma, XFCE, Hyprland…)

## Star History

<a href="https://www.star-history.com/?repos=BryanBradfo%2Fcourant&type=date&logscale=&legend=bottom-right">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=BryanBradfo/courant&type=date&theme=dark&logscale&legend=bottom-right&sealed_token=tqJ08SHpQswHLVhuZ6KpiNlh3Zwgii1dnxOXQGo4Z3sJQ6zfycE-oDdtFcvO-1CVZidBMn8jFsYj_maWysAVLgrPAA1gxRcKf3N8wqN7G93WU1jR9qm0_UF3Rbuxq6XsFTzjTNqZAZzd1N3gTNtPUHHHQdc-DuIOzNL-RSZ3NGm9Pr4toVShX5qYCZg4" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=BryanBradfo/courant&type=date&logscale&legend=bottom-right&sealed_token=tqJ08SHpQswHLVhuZ6KpiNlh3Zwgii1dnxOXQGo4Z3sJQ6zfycE-oDdtFcvO-1CVZidBMn8jFsYj_maWysAVLgrPAA1gxRcKf3N8wqN7G93WU1jR9qm0_UF3Rbuxq6XsFTzjTNqZAZzd1N3gTNtPUHHHQdc-DuIOzNL-RSZ3NGm9Pr4toVShX5qYCZg4" />
   <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=BryanBradfo/courant&type=date&logscale&legend=bottom-right&sealed_token=tqJ08SHpQswHLVhuZ6KpiNlh3Zwgii1dnxOXQGo4Z3sJQ6zfycE-oDdtFcvO-1CVZidBMn8jFsYj_maWysAVLgrPAA1gxRcKf3N8wqN7G93WU1jR9qm0_UF3Rbuxq6XsFTzjTNqZAZzd1N3gTNtPUHHHQdc-DuIOzNL-RSZ3NGm9Pr4toVShX5qYCZg4" />
 </picture>
</a>

## License

MIT — see [LICENSE](LICENSE).
