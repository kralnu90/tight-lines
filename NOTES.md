# Tight Lines – handover notes

Survival fishing adventure for phones by Kralnu Games. Ideas, design and testing by Kris; built with Claude.
Live at kralnugames.com (GitHub Pages from this repo). Design notes live in the pinned Claude Doc "Tight Lines – Design Notes".

## Files
- `index.html` – the whole game (one IIFE script). Key sections are marked with `/* ---------- Name ---------- */` comments.
- `sw.js` – service worker. Bump `CACHE` with every release.
- `version.json` – must match `VERSION` in `index.html`; the in-game updater compares them.
- `art/` – painted backdrops (river, lake, coast), inn pictures and travel films supplied by Kris.
- `icons/`, `manifest.webmanifest` – PWA install.

## Release checklist (Kralnu Standard)
1. Bump `VERSION`, `version.json` and the `sw.js` cache name together.
2. Add a `CHANGELOG` entry (What's new).
3. Post a news update on the hub and refresh the game's card.
4. Update this file.

## Controls (Settings → Controls)
- Swipe: drag down to cast; in a fight drag left/right to steer, up/down to raise/dip the rod.
- Tilt: phone left/right steers, tip back/forward raises/dips (Calibrate sets level for both). Hold anywhere on screen to reel.
- Motion cast: hold the button, flick the phone. Motion strike: yank back or side sweep to set the hook.
- Keyboard: Space/W reel, A/D steer, E/Q raise/dip, P pump, N net.

## Fight tuning (as of v0.44)
- Fish stamina ×1.1 on top of species/difficulty values (25% was too much).
- First 2.5 s of a fight the line can't snap; pull and rod pressure ramp in over 3 s. Snap needs 0.45 s over 100%.
- Rod raised: +32% pull, more stamina drain, shorter runs; dipped: −38% pull, softer bolt jolts, slack risk.
- Edge glows: sides gold/red = fish heading; top/bottom blue = raise/dip hint.

## Sound (v0.45)
- `SND` engine near the top of the script. Synthesised Web Audio sounds (v0.44) are the fallback; recorded sounds and music from the private **kralnu-vault** (Tight Lines kit) play on top once loaded.
- Recorded audio lives in `audio/v1/*.pak`: scrambled packs, because most sounds are paid (GameDev Market licence: ship inside the game, never as loose files). **Never commit raw .ogg/.wav from the vault to this public repo.**
  - Rebuild with `python3 tools/build-audio.py ../kralnu-vault/kits/tight-lines` (needs ffmpeg). It levels every sound's loudness and writes `sfx.pak` (20 effects + ambience loops, 3.6 MB) and one `m_<track>.pak` per music track.
  - If a pack's contents change, bump the folder to `audio/v2/`, update `readPak`'s path and `AUDIO` cache name in `sw.js` so players get the new files.
- Effects: plop (cast lands), bubbles (take), small splash (hook), jump splash by fish weight (<2 light, <8 heavy, else dive), flap on landing, coin + fill, level-up jingle, bonus fanfare (new species / PB / legend), bag thump into keep net, dock creak on boats. Reel ratchet, drag, line creak, snap, nibble plip, fire, bell and wildlife chirps stay synthesised.
- Ambience loops: lake lapping, sea, rain, woodland rain with birds (day, inland), birdsong (day, inland). The river keeps its synth babble (no river recording in the kit).
- Music (Andrey Sitkov): menu_theme (title), town (inn), evening (home, dusk, night), storm (rain/wind), river (river by day), lake_day (lake/coast by day), big_catch_tension (fighting a Very rare / Legendary / legend). Each track is fetched only when first needed and streamed through an `<audio>` element (decoding whole tracks would eat phone memory); 3 s crossfades.
- Volumes: `save.settings.musVol` (default 0.45), `sfxVol` (0.8), `ambVol` (0.6). Music at 0% downloads nothing.
- `sw.js`: `sfx.pak` is saved on install; music is saved the first time each track plays. Audio uses its own cache (`tightlines-audio-v1`) that survives game updates.
- Known limits: volume balance was set by measuring loudness, not by ear, so it needs a listen on a real phone. iPhone Safari may not play Ogg files, in which case it falls back to synth effects and no music (Android is fine). Unused kit sound: `reel_tick_loop_standin` (the synth reel follows the line tension better) and `boat_paddle` (packed, not yet hooked up).

## Still to do (Phase 6)
- Tune the fight from a real phone test session (consider a "how it got away" log).
- Lure mode (slow reel to tempt, then strike; GTA VI-style), using motion strike.
- Selfie-stick Rod Mode: auto reel, Bluetooth remote button (Android app), sound-led fight cues, safety reminder.
- Art pass (painted boat spots, more realistic fish/catch cards), first-10-minutes playtest, hub post, itch upload. Play Store only when 101% done.
