# BBL live scores app

An unofficial fan app for the BBL and WBBL. Pick a league on the opening page, then get live scores with animated sixes, fours and wickets, the bat flip, venue weather, scorecards, fixtures and results, team news, the ladder with squads, and the leading run-scorers and wicket-takers.

It is one static page, `index.html`, with no build step and no keys.

## Put it online

1. In this repository, open Settings, then Pages.
2. Under "Build and deployment", choose "Deploy from a branch", then `main` and `/ (root)`, and save.
3. After a minute or so the app is at https://4ycndw7p2k-jpg.github.io/bbl-live-scores-app/

On an iPhone, open that address in Safari, tap Share, then "Add to Home Screen".

## Run it locally

`python3 -m http.server 8000`, then open http://localhost:8000

## Files

- `index.html`: the whole app, with the team logos embedded
- `manifest.webmanifest`, `icon.png`: home screen name and icon
- `wbbl-logo.png` (optional): add this file to replace the drawn WBBL badge
- `build.py`: re-embeds logos, or makes a preview page from a saved copy of the data

## Data

Scores come from ESPN's public web feed, which is undocumented and could change. Weather comes from [Open-Meteo](https://open-meteo.com). Squads list players named in a team this season, and the yellow cap table is added up from the season's scorecards. Team names and logos belong to their owners.
