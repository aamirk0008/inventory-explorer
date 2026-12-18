# SpendOptix Inventory Explorer

Inventory explorer for Indian OTT, CTV and web ad inventory. Data is derived by documented heuristics (see docs/decisions.md).

## Run locally
    npm install
    npm run dev        # http://localhost:5173
    npm test           # reach rules and the test brief
    npm run build      # production build in dist/

## Rebuild the data (needs Python 3.9+)
    npm run data

## Layout
- data/raw: input CSV
- scripts: step1 to step5 data pipeline
- data/properties_final.json: pipeline output, copied to src/data/properties.json
- src/lib/reach.js: filter matching and reach rules
