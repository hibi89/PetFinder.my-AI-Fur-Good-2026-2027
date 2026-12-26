# Same Spot

[Watch the 78-second English demo](https://hibi89.github.io/PetFinder.my-AI-Fur-Good-2026-2027/Same-Spot-EN.mp4) · [Music only](https://hibi89.github.io/PetFinder.my-AI-Fur-Good-2026-2027/Same-Spot-Score.mp4) · [Silent YouTube edition](https://youtu.be/K7AhIw6m0zU)

The walkthrough uses the fictional Maple sample and an original instrumental generated with Sound. The English edition includes synthesized narration. All editions have the same on-screen explanations.

**[Open the studio](https://hibi89.github.io/PetFinder.my-AI-Fur-Good-2026-2027/) · [Notebook](Same-Spot.ipynb) · [PetFinder.my AI Fur Good](https://www.kaggle.com/competitions/petfinder-ai-fur-good)**

Which picture from today looks most like the day you brought your pet home? Same Spot ranks candidate portraits, lets you line up a pair and makes an adoption anniversary card. The download is free. Send a gift directly through PetFinder.my or opt in to a giving QR on the card.

## Try it

1. Drag the thread through Maple's portrait. Pick another thumbnail. Maple is an AI-generated example with fictional dates and four manually placed eye marks on the front views.
2. Replace the example with one first-day photo and up to 12 current portraits of the same pet. The first upload clears **both** sides of the sample. JPEG, PNG or WebP, each 40 px or longer on both sides, at most 12 MB and 32 MP. Center the face in a square crop before selecting the file.
3. Choose a match or override it. For front views, use **Align eyes** and mark the left then right eye as seen on each picture. Arrow keys move the cursor, Shift moves faster and Enter places a point. Choose side by side when a face is turned away.
4. Write a note and save a 2000 × 2400 PNG. The QR is optional and off by default. Review the images, name, dates and note before sharing.

### Where information goes

Pictures, scoring and rendering stay in the browser. No upload service, API key, login, analytics, redirector, tracking ID or payment processing. Hosting can receive ordinary page requests. Leaving the page clears unsaved work. The outgoing button and optional QR share a fixed [official sponsorship URL](https://www.petfinder.my/sponsorship.htm). Following it takes the visitor outside the app. We never fetch data from that site. There is no donation counter or revenue claim. Independent project with no affiliation or partnership implied.

## How ranking works

A custom pairwise linear ridge model predicts a relative score from 25 image features. Training uses a seeded simulator with pose, lighting, blur, fur, occlusion and background changes. Its target combines the movement of six hidden landmarks with blur and obstruction penalties. No web photos, sponsor listings, face APIs or real owner data are used to train it.

[train.py](train.py) fits on 900 albums, tunes on 180 and holds out 360 with six candidates each. [model.js](model.js) contains the learned weights. [rank.js](rank.js) computes the same features from 40 × 40 grayscale grids on device. Similarity uses five spatial windows, so a change in framing can overwhelm the face. The ranker never infers identity, detects eyes, or predicts adoption or donation outcomes.

| Method | First pick matches proxy | Proxy winner in top three | Mean excess loss × 100 |
|---|---:|---:|---:|
| Last in list | 16.94% | 50.56% | 6.568 |
| Sharpness | 21.11% | 60.28% | 5.358 |
| Whole-frame correlation | 21.67% | 53.33% | 5.261 |
| Center correlation | 29.72% | 60.28% | 4.560 |
| Pairwise ridge | 51.39% | 83.33% | 2.099 |

These results apply only to the simulator. A percentile bootstrap over test albums gives 46.4–56.9% for top one. One strong front-facing demo is not a real-world evaluation. Owners should override poor suggestions.

## Reproduce

Serve the repository using Python 3 with `python -m http.server 18802 --bind 127.0.0.1` then visit http://127.0.0.1:18802/. The web app itself runs with HTML, CSS and plain JavaScript.

Run [Same-Spot.ipynb](Same-Spot.ipynb) top to bottom on CPU with NumPy and Matplotlib. No network, downloads or GPU required. To rebuild from a terminal, use Python 3.11 with NumPy, run `python train.py` and refresh the studio. The notebook duplicates training code to run independently. `python make_notebook.py` rebuilds its source with nbformat. `python make_qr.py` rebuilds the QR using OpenCV locally.

- `python test_rank.py` needs Node.js and NumPy. It compares all features, scores and rankings on 60 new pairs with a numerical tolerance of 1e-9.
- `python test_studio.py` needs Python Playwright, Microsoft Edge, NumPy, opencv-python and the running local server. It tests four display widths, malformed inputs, real file selection with the sample in a new order, keyboard control, human override, eye marks, invalid dates, PNG export and QR decoding. It checks for unexpected requests while editing and never opens the gift link.

## Impact and operating cost

The customer gets a keepsake without pressure to pay. Family who receive a card with the QR can independently support the platform. [Margin.csv](Margin.csv) gives illustrative monthly sensitivity for 1,000 users. At 2% conversion and RM20 a gift, gross gifts would be RM400. Allowing 3% + RM1 each for processing and 2% for refunds leaves RM360 for the recipient. Separately budget RM40 for hosting contingency and maintenance. Combined surplus would be RM320. No fees, conversions or gifts were observed. The developer receives zero and would have to fund ongoing operations. The static demo uses free hosting, local inference and no paid API.

First validate suggestions with consenting households and a blind non-ranked baseline. Then, only with recipient cooperation, compare verified net gifts per randomized visitor between a static giving link and the keepsake experience. Reconcile refunds, separate clicks from payments, and never use self-reported gifts to award benefits.

## Credits

IL LABS · 2026–2027. Original interface and procedural data. Maple's fictional four-photo sheet was generated with OpenAI image generation. AI assistance was used for design, implementation, analysis and documentation. System fonts. [Early Korean concept](BLUEPRINT.ko.md) is retained for provenance. The current version uses free export and optional direct support in place of the initial paid card concept.
