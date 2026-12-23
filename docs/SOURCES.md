# Scriptural sources

Every place and every tour step in the app names the passage it comes from. The full list with texts is in `src/story/places.ts` and `src/story/tours.ts`.

| Passage | What it gives | Used for |
|---|---|---|
| SB 1.11 | The Lord's return: conch, decorated gateways and roads, gardens and orchards, women on the roofs, flowers | Gateway, avenue, ramparts, gardens, "The Lord Returns" |
| SB 10.50.45–57 | The fortress in the sea, twelve yojanas; Viśvakarmā's planning; crystal storeys, golden peaks and vessels; Sudharmā and the pārijāta | City plan, houses, treasuries, "The Founding" |
| SB 10.59.38–40 | The pārijāta planted in Satyabhāmā's garden, followed by bees | Satyabhāmā's court |
| SB 10.69 | Nārada's visit: lakes, palaces, coral pillars, sapphire walls, pearl canopies, peacocks; one Lord in every home | Rukmiṇī's palace, tableaux, "Nārada Muni's Visit" |
| SB 10.70 | The Lord's morning and His going to Sudharmā | Sudharmā, "A Morning in Dvārakā" |
| SB 10.90.1–7 | Elephants, horses, gardens, lotus lakes | Streets, lake, "Evening" |
| SB 11.7.3, 11.30.47, 11.31 | The departure; the sea covers the city and spares the Lord's residence, where He is always present | "The Departure, and the Sea" |

## How the Sanskrit was checked

1. 28 passages were collected from Bhaktivedanta VedaBase and compared with the GRETIL e-text. Transliteration agreed in all 28.
2. `tools/verses.py` turns the Devanagari into roman letters by program and compares it with the transliteration, letter by letter. All 28 agree after these corrections:
   - 10.50.52: `ratna-kūtaiḥ` is read as `ratna-kūṭaiḥ` ("jewelled peaks"). Both e-texts print *t*. This is our emendation.
   - 10.59.38–39: `mahendryāṇyā` was garbled in the Devanagari; `pārījātam` corrected to `pārijātam`.
   - 10.69.2: `dvy-aṣṭa` was garbled in the Devanagari.
   - 10.70.18: `tatropavistaḥ` corrected to `tatropaviṣṭaḥ`.
   - 10.90.5: `patnīnāṁ eka` written `patnīnām eka`.

The two e-texts are related, so agreement between them guards against misprints. It is not a critical edition. Corrections are welcome.

## What is not in scripture

The app marks each place as *named in scripture*, *drawn from context* or *artistic addition*, and says what was imagined. The harbour, the street grid, the position of each building, the look of every façade, and the garden plans are ours.

The palaces of Rukmiṇī, Satyabhāmā and Jāmbavatī are given names and characters by tradition and by us. The verses of SB 10.69 do not name the queen of the first palace Nārada enters; the VedaBase chapter summary identifies her as Rukmiṇī, and we follow that.

## Sacred personalities

No figure of Kṛṣṇa, Balarāma, the queens or Nārada is modelled. Presence is shown by a prepared throne, white parasol, cāmaras, garland, flute, facing āsanas, a dice board, a sacred fire and a cradle. They have no invented dialogue and are never controlled by the visitor.

## Archaeology

Kept in a separate exhibit (`src/story/exhibit.ts`) with fourteen references, and never mixed into the city.
