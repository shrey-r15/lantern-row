# Lantern Row

Turn a folder of notes into a moonlit 3D town you can walk around in your browser.

![The street at night](covers/street.jpg)

Each shop is a subject. Walk in, pick a poster on the wall and your notes open. It works with plain Markdown and with Obsidian folders.

- **Four shops** you can rename, repaint and fill with your own notes
- **Live Obsidian link** that only reads your files and never changes them
- **A notes editor** with covers, folding sections, highlights and search
- **Three townspeople** who answer questions and set a daily quiz (optional, needs a DeepSeek key)
- **A quay with a rowing boat**, for when you need a break
- **Mac, iPhone and iPad app** built from the same files

![The quay under a galaxy sky](covers/nebula.jpg)

## Run it

You need [Node.js](https://nodejs.org) 20 or later. There is nothing else to install.

```
git clone https://github.com/shrey-r15/lantern-row.git
cd lantern-row
node server.mjs
```

Then open http://localhost:3000 in Chrome or Edge. Use the same address each time, because folder links and saved notes belong to that address.

Walk with W A S D, look with the mouse and press E to open or talk to things. On a phone, use the touch controls.

## Add your notes

**Link an Obsidian folder:** All notes > Link or import > pick a shop > choose the folder. Every subfolder becomes a poster. This needs Chrome, Edge or the app.

**Write or import:** you can also write notes on the site or import Markdown files. These are saved in your browser only.

**Pictures:** if a note's pictures are in a different folder, as Obsidian's `attachments` often is, the note shows a button to choose that folder. It only asks once.

**Formatting:** `## ` starts a section that folds, `==text==` highlights, and callouts such as `> [!tip] Key point` become coloured boxes.

**Back up:** All notes > Back up or restore saves notes, covers and shop names as one file. It never includes your key or notes linked from Obsidian.

## Make it yours

Press **Edit shops** (top right) to change each shop's name, colour and posters. `shops.js` holds what a new visitor sees first.

## Talk to the townspeople

Walk up to the lamplighter, the boatman or the scholar and press E. They use [DeepSeek](https://platform.deepseek.com/api_keys), so you need a key:

```
cp .env.example .env
```

Paste your key into `.env` and save. The same file sets how many answers each visitor, and everyone together, can have in a day. Without a key there, each visitor is asked for their own.

## The app

Open `app/LanternRow.xcodeproj` in Xcode, choose **My Mac** or a device, and press Run. For your own iPhone or iPad, choose your Apple account as the Team under Signing & Capabilities. If Xcode says the bundle identifier is taken, change it to something of your own.

## Change the town

The town is modelled in `blender/` and baked into `world/`, which is what the site loads. You only need this to change the model.

1. `python3 blender/fetch.py` downloads the textures and models (320 MB, from Poly Haven).
2. `blender -b --python blender/render.py -- street` renders a still (`street`, `square`, `history` or `quay`).
3. `blender -b --python blender/bake.py -- .75 64` bakes the light for the site. Add a folder and zone names to redo only part of it: `-- .75 64 world land,ai`. Zones are `street`, `square`, `quay`, `history`, `land`, `ai` and `projects`. Delete a zone's `env.webp` first if you changed what its shiny things reflect.
4. The galaxy sky is `world/nebula.webp`. To remake it, run `blender -b --python` on `blender/nebula/1_galaxy.py` and then `2_sky.py`, both from the same empty folder.

## Not tested yet

Safari, Firefox, older laptops and real phones. If you try one, please open an issue and say how it went.

## Licence

MIT. See `LICENSE`, and `THIRD_PARTY.md` for the libraries and models it uses.
