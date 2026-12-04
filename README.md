# ⚽ Kannada Kicks

A fun, tablet-friendly Kannada coach for a Class 4 child (ICSE, *Kali Kannada 4* textbook) with football-style games.

**Open it:** https://rajaramsrinivasan.github.io/kannada-kicks/
On the tablet, use **Add to Home Screen** (Safari: Share button; Chrome: ⋮ menu). It then opens like an app and works offline.

Progress is saved on the device only. No personal data is stored in this repo.

## Natural voices (ElevenLabs)

Every word and English instruction can be pre-recorded once with ElevenLabs. The API key stays in a GitHub secret and is never in the app.

1. **Settings → Secrets and variables → Actions → New repository secret**
   Name: `ELEVENLABS_API_KEY`, value: your ElevenLabs API key.
2. In ElevenLabs, open **Voices → Voice Library**, filter **Language: Kannada**, pick a warm, clear voice, **Add to my voices**, and copy its **Voice ID**.
3. **Actions → Record voices (ElevenLabs) → Run workflow**
   Paste the voice ID. Keep **limit = 20** for a test run first.
4. When the run finishes (green tick), open the app and listen. If you like the voice, run it again with **limit = 0** to record everything (~1,700 lines, about 22,000 characters of credit).

Re-running later only records new lines. Changing the voice re-records everything with the new voice.

`tools/speech_list.json` lists every line the app can speak. It is regenerated whenever the app's content changes.
