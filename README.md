# G5100 AI Benchmarks

A static site and benchmark data repository for MobiWire Genio AI.

Live site: <https://mobiwire-us.github.io/G5100-AI-benchmarks/>

## Repository Structure

```text
G5100-AI-benchmarks/
├── .github/workflows/deploy.yml   # GitHub Pages build and deployment workflow
├── Website/                       # Frontend source code (Vue 3 + Vite)
├── Rawdata/                       # Raw benchmark logs and test data
├── Docs/                          # Related documentation
├── AOIReview_WebDemo/             # SMT AOI review web demo (Flask + ResNet18 ONNX)
└── AOIReview_Genio720_Deploy/     # Genio 720 NPU deployment assets (NeuroPilot EP)
```

The `.gitkeep` files in `Rawdata/` and `Docs/` are placeholders and can be replaced with real files.

## AOI Review Demo

`AOIReview_WebDemo/` is a runnable demo: a ResNet18 classifier re-judges SMT component crops
reported as NG by the AOI machine, shown in a 9-up web grid with live Genio 720 telemetry. It ships
with the model (43 MB external weights) and 723 gallery images.

```bash
cd AOIReview_WebDemo
pip install flask numpy pillow onnxruntime
python3 app.py --port 8080
```

`AOIReview_Genio720_Deploy/` contains the NeuroPilot execution provider libraries (v0.4.0,
`linux-aarch64`) and a board-side self-check script. Images are committed only in
`AOIReview_WebDemo/gallery_images/` and are resolved relative to `app.py`; the deploy guide
describes the exact `/opt/aoi-review/` layout on the board.

See [`AOIReview_WebDemo/README.md`](AOIReview_WebDemo/README.md) and
[`AOIReview_Genio720_Deploy/README.md`](AOIReview_Genio720_Deploy/README.md) for details.

The training image archive (`Rawdata/AOI_Review_train_images.tar.xz`, 8603 labelled crops) is
documented in [`Docs/AOI_Review_Training_Images.md`](Docs/AOI_Review_Training_Images.md).

## Local Development

Node.js 20 or later is required.

```bash
cd Website
npm ci
npm run dev
```

The development server runs at <http://localhost:5173> by default.

To build the production bundle:

```bash
cd Website
npm ci
npm run build
```

The build output is written to `Website/dist`. This directory is ignored by `.gitignore` and should not be committed.

## Deployment

Pushing to the `main` branch triggers `.github/workflows/deploy.yml`:

1. Run `npm ci` and `npm run build` in the `Website/` directory
2. Upload `Website/dist` as the GitHub Pages artifact
3. Deploy to <https://mobiwire-us.github.io/G5100-AI-benchmarks/>

Vite is configured with relative asset paths (`base: './'`), so the site works under the repository subpath without changing the Pages URL.
