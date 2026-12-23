# शहादा राइड (Shahada Ride)

A 3D open-world driving game on the real street map of Shahada, Nandurbar district, Maharashtra. It runs in the browser on phones and computers, with nothing to install.

शहादा की असली सड़कों पर बाइक, ऑटो, कार या ट्रैक्टर चलाइए, सवारी को समय पर पहुँचाइए और धमाल कीजिए।

## Play

Open `index.html` in a browser. An internet connection is needed, because Three.js and the font load from a CDN.

To give the game its own link with GitHub Pages: **Settings > Pages > Deploy from a branch > main > / (root)**.

## Controls

| Action | Computer | Phone |
| --- | --- | --- |
| Drive | W A S D or arrow keys | On-screen buttons |
| Drift | Space | |
| Horn (hold it: people and animals move aside) | H | हॉर्न |
| Look around | Move the mouse, or Q and E; wheel zooms | Drag on the picture |
| Camera: behind, above, driver seat | C | Camera button |
| Radio: next station | T | Radio button |
| Back to road | R | Reset button |
| Full map | M | Tap the small map |
| Repair | F | Repair button (shown when damaged) |
| Portrait or landscape | Resize the window | Turn the phone, or use the rotate button |
| Pause | P or Esc | Pause button |

## Rules

- Stop inside the yellow ring to pick up or drop a passenger. The vehicle brakes by itself there when you let go of the gas.
- Every player starts with ₹500. Money is remembered in the browser.
- A repair costs ₹100, and is free for a player who has less than ₹100.
- Bumping carts, vehicles and people gives mayhem points. Every 500 points is a level, and each level pays ₹100. Hits in quick succession multiply the points up to 5 times.
- Dogs always dodge. Bumping a donkey costs ₹50.
- Languages: Marathi (default), Hindi and English, changed with one button on the start and pause screens.

## Radio

The four stations play original tunes that are composed and performed in code, so there is no licensed music in this repository. "My songs" plays audio files that the player picks on their own device. The files are not uploaded.

## Files

- `index.html`: the whole game (HTML, CSS and JavaScript)
- `voices.js`: what people shout, in three languages. The game also runs without it, with text only
- `data/map.json`: roads and river, the same data that is embedded in `index.html`
- `CHANGELOG.md`: what changed, in which branch and commit
- `voices/`: the original recordings
- `tools/pack_voices.py`: cuts the recordings into lines and packs them into `voices.js`
- `tools/trace_map.py`: the script that produced the map data

To make another town, replace `MAP`, `PLACES`, `AREAS`, `ROADS` and `TOWN` in `index.html`.

## Credits

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the Open Database License (ODbL). Roads, the river and villages follow the map. Neighbourhood names come from published local addresses, so their exact positions are approximate. Houses, shops and shop names are invented. 3D engine: [Three.js](https://threejs.org) (MIT).

Voices: made with [ElevenLabs](https://elevenlabs.io).

## Author

Created by [Tahir Mansuri](https://github.com/TahirMansuri).

## Android ऐप

`android/build.sh` चलाने पर `android/build/shahada-ride.apk` बनता है। ज़रूरी औज़ार फ़ाइल के ऊपर लिखे हैं।

## निर्माता

**ताहिर हुसैन नज़ीर मंसूरी** (Tahir Husen Najir Mansuri)
लीड सिस्टम इंजीनियर, विभागाध्यक्ष, असिस्टेंट प्रोफ़ेसर

## आवाज़ों का श्रेय

- कार का इंजन: Ivan "qubodup" Gabovitch, CC BY-SA 3.0. बस का इंजन: Mike Koenig, "Stephan", "SpeedJunkie", Marianne Gagnon, CC BY-SA 3.0. दोनों SuperTuxKart से, लूप और आवाज़ का स्तर बदला गया। `sounds.js` भी CC BY-SA 3.0 में है।
- कुत्तों का भौंकना: felix.blume, ahill86, UnderlinedDesigns (freesound.org), CC0. ESC-50 संग्रह से।
- बारिश: "Wind and Sprinkling Rain", asbestos bill (freesound.org), CC0. ESC-50 संग्रह से।
- धुन के वाद्य: MuseScore General SoundFont (MIT)। धुन इसी गेम के लिए बनी है।
