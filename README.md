# Dvārakādhāma

An explorable 3D city in the browser, imagined from the Dvārakā of the Śrīmad-Bhāgavatam. You can walk it, sail to it, fly over it, or be led through it by narrated tours in English and Hindi.

**Open it: https://nipunbatra.github.io/dvaraka-dhama/**

> This is an artistic, devotional visualization. It is not an archaeological reconstruction. A separate exhibit inside the app covers what archaeologists have and have not found.

## Run it

```bash
npm install && npm run dev
```

Then open http://localhost:5188. For a static build, `npm run build` writes `dist/`, which any web server can host. No backend, account or paid service is needed.

It needs a browser with WebGL 2. If the picture is slow, choose a lower quality in Settings; the app also lowers it by itself.

## What is inside

- **Places:** a sea gate and ramparts, the royal avenue, a market, houses, a lotus lake, a temple, gardens, treasuries, stables, the Sudharmā hall, and the palaces of Rukmiṇī, Satyabhāmā, Jāmbavatī and many other queens.
- **Ways to move:** walk, follow a pilgrim in third person, fly, or arrive by boat. A painted map takes you to any place. Walking speed is adjustable.
- **Tours:** the arrival, the founding, the Lord's return, Nārada's visit, a morning, an evening, the departure, the palaces, and the gardens.
- **Notes:** each place has its Sanskrit name, passage, retelling and, where checked, the verse. Every note says what comes from scripture and what was imagined.
- **Time of day**, with sunrise, afternoon, lamplit evening and moonlight.
- **Sound:** narration, music and surroundings each have their own switch.
- **Languages:** English and Hindi throughout, including narration. Gujarati for the interface, place notes and tour captions, without narration; the archaeology exhibit is in English and Hindi.
- **VR** is experimental and has not been tried on a headset.

No figure of Kṛṣṇa, Balarāma, the queens or Nārada is modelled. Their presence is shown by a prepared throne, a garland, a flute, a sacred fire. See [docs/SOURCES.md](docs/SOURCES.md).

## Pictures

`gallery/` holds 4K stills and phone wallpapers taken in the app.

![The palace at dusk, across the lotus lake](gallery/01-palace-at-dusk.jpg)

![The royal avenue](gallery/03-royal-avenue.jpg)

## Rebuild the assets

The models come from Python scripts, so nothing is hand-edited. Blender 5 is needed.

| Step | Command |
|---|---|
| City models | `tools/build_assets.sh` then `node tools/far_lod.mjs` |
| Compress for the web | `tools/compress_all.sh` |
| City plan | `python3 tools/layout.py` |
| Check the Sanskrit | `python3 tools/verses.py` |
| Environmental sound | `python3 tools/audio/synth.py` |
| Film | `node tools/film.mjs render`, `node tools/film_titles.mjs`, then `tools/film_mix.py` with `prep`, `audio`, `picture`, `mux` |

`assets_raw/` (uncompressed models) is not in the repository. The scripts recreate it.

## Publish

`.github/workflows/pages.yml` builds and deploys to GitHub Pages on every push to `main`. In the repository settings, set Pages to deploy from GitHub Actions.

## Documents

- [Scriptural sources and how the Sanskrit was checked](docs/SOURCES.md)
- [Attribution, licences and AI use](docs/ATTRIBUTION.md)
- [Asset contract for 3D models](docs/ASSET_CONTRACT.md)

Code is under MIT; original texts, models, sounds and images are CC BY 4.0.
