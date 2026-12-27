# BBL live scores app

An unofficial fan app for the BBL and WBBL. Pick a league on the opening page, then get live scores with animated sixes, fours and wickets, the bat flip, venue weather with a match rain forecast, scorecards, a win chance chart, fixtures and results, team news, the ladder with squads, and the leading run-scorers and wicket-takers.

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
- `build.py`: re-embeds logos, or makes a preview page from a saved copy of the data
- `model/`: how the win chance was fitted. Run `fetch.py` then `fit.py` inside that folder (needs numpy and scipy)

## Win chance

A simple model of our own, not CricViz's WinViz. It uses runs, wickets, balls left and the league, fitted to 213 BBL and WBBL matches from 2022 to 2026. Tested on seasons left out of the fit, it picked the winner 64 to 72% of the time during the first innings, rising to 91% in the last five overs of the chase. It doesn't know about players, pitch or weather.

## Data

Scores come from ESPN's public web feed, which is undocumented and could change. Weather comes from [Open-Meteo](https://open-meteo.com). Squads list players named in a team this season, and the yellow cap table is added up from the season's scorecards. Team names and logos belong to their owners.
