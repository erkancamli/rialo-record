# Rialo Record

Fan made archive of the Rialo community: every Builder Hub and Shark Tank pitch, every weekly Spotlight wall and every Friday quiz final, with a page for each member.

Live site: https://rialo-record.netlify.app

Made by ecamli. Not an official Rialo site.

## Layout

- `site/` is the published website. Netlify serves this folder as is, there is no build step.
  - `data.js` projects (`PROJ`), Spotlight walls (`WEEK`), regions and aliases
  - `desc.js` long project descriptions
  - `quiz.js` Friday quiz finals, one line per final: `YYYY-MM-DD|user:score,...` (`a&b` marks a tie)
  - `status.js` last link check for every demo
  - `img/wNN.webp` Spotlight wall images (`img/t/` holds the thumbnails)
  - `p/` project pages, `u/` member pages, `new/`, `fix/`, `badge/`, `feed.xml`, `sitemap.xml`
- `tools/` scripts used to build the static pages and share images.

## Deploy

Netlify is linked to this repository. Every push to `main` publishes `site/`.
