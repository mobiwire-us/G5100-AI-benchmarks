# G5100 AI Benchmarks

A static site and benchmark data repository for MobiWire Genio AI.

Live site: <https://mobiwire-us.github.io/G5100-AI-benchmarks/>

## Repository Structure

```text
G5100-AI-benchmarks/
├── .github/workflows/deploy.yml   # GitHub Pages build and deployment workflow
├── Website/                       # Frontend source code (Vue 3 + Vite)
├── Rawdata/                       # Raw benchmark logs and test data
└── Docs/                          # Related documentation
```

The `.gitkeep` files in `Rawdata/` and `Docs/` are placeholders and can be replaced with real files.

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
