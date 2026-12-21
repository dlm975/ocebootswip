# Review transcripts (size & fit research)

Captions from Soccer Reviews For You (SR4U, @Soccerreviewsforyou) and Unisport
(@unisport, JayMike) boot reviews, grouped by the boot generations OCEBOOTS has
collections for. Claude reads them and writes a short size/fit note per
generation, in our own words, with the reviews credited. Transcripts are research
input only; they are never published on the site.

Not part of the theme: Shopify ignores this folder.

## Run it (home computer, Windows or Mac)

YouTube blocks caption requests from cloud servers, so this step runs at home.

1. Install Python 3 (python.org; on Windows tick "Add python to PATH").
2. Open a terminal in this folder (`scripts/review-transcripts`) and run:

   ```
   pip install -U youtube-transcript-api
   python fetch_transcripts.py --only hypervenom
   ```

   That's the pilot (a handful of videos, a minute or two). If it says "ok" for
   most of them, run everything:

   ```
   caffeinate -i python fetch_transcripts.py --per-gen 3
   ```

   (`caffeinate -i` keeps a Mac awake; leave it off on Windows.) It waits 15–30
   seconds between videos and rests 5 minutes every 20, so 3 per generation takes
   a few hours: fine to leave overnight. If YouTube pauses it, it waits an hour and
   carries on by itself. Stopped early? Run the same command again: it resumes.
3. Upload `out/review-transcripts.zip` to Claude.

## Files

- `videos.csv`: the video list (generation, channel, id, title). Built by
  `build_video_list.py` (works anywhere; rerun to refresh with new uploads).
- `generations.py`: the generations and the title patterns that match them.
  Takedowns (Academy, Club, .3), turf, indoor and kids models are left out.
- `fetch_transcripts.py`: fetches the captions into `out/` (not committed).
