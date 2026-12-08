# Alerson Morales — Junior Software Developer (Python & React)

[![Quality checks](https://github.com/natanaelprogimo-afk/portfolio/actions/workflows/quality.yml/badge.svg?branch=main)](https://github.com/natanaelprogimo-afk/portfolio/actions/workflows/quality.yml)

Early-career developer in Uruguay, looking for **100% remote junior roles** in Python/backend, React frontend, or QA and test automation.

**Languages:** Spanish (native), English (C1), Portuguese (intermediate)
**Contact:** [moralesalerson@gmail.com](mailto:moralesalerson@gmail.com) · [LinkedIn](https://www.linkedin.com/in/alerson-anatael-morales-pintos-4a4634325/) · [Upwork](https://www.upwork.com/freelancers/~016487e77ebf028c40)

[**Portfolio (English)**](https://natanaelprogimo-afk.github.io/portfolio/en/) · [**Portafolio (Español)**](https://natanaelprogimo-afk.github.io/portfolio/es/) · [**Recruiter brief**](https://natanaelprogimo-afk.github.io/portfolio/en/hiring/) · [**Résumé (PDF)**](https://natanaelprogimo-afk.github.io/portfolio/resume-en.pdf)

## Work you can run and check

Every example below is public, uses synthetic data, and ships with tests.

| Example | What it shows | Open |
| --- | --- | --- |
| Python CSV reconciliation | Compares two CSV feeds with decimal-safe money checks and reports match, mismatch, missing and extra rows | [Source and tests](examples/csv/) |
| Python HTTP API with SQLite | Input validation, idempotent requests, conflict handling and unit tests (runs locally, not hosted) | [Source and tests](examples/backend/) |
| SQL reporting | Schema, indexes, window functions and query plans | [Queries and tests](examples/sql/) |
| Browser engineering lab | CSV comparison, idempotency and event aggregation in plain JavaScript | [Run in browser](https://natanaelprogimo-afk.github.io/portfolio/en/labs/) |
| This portfolio | React and TypeScript, English and Spanish routes, accessible components, CI with browser tests | [Source](src/) |

Read the write-up for each one in the [engineering case studies](https://natanaelprogimo-afk.github.io/portfolio/en/cases/).

## Other experience

- **Two business websites** for a dental practice and a paint retailer. Completed for clients; URLs and screenshots stay private until the clients give permission.
- **Catalog Integrity Engine**: internal prototype for finding mismatches between product feeds.
- **AI Automation Factory** and **VYRA Fitness**: private projects in development. No production use, customers or app-store release is claimed.

## Run it locally

Requires Node.js 22.12 or newer and Python 3.11 or newer.

```bash
npm ci
npm run dev        # start the site
npm run build      # typecheck and build
npm run lint
npm test

python -m unittest discover -s examples/csv -p "test_*.py" -v
python -m unittest discover -s examples/backend -p "test_*.py" -v
python -m unittest discover -s examples/sql -p "test_*.py" -v
```

GitHub Actions also runs browser end-to-end tests and automated axe-core accessibility checks on every push. These checks are not an independent accessibility certification.

## Repository map

| Path | Contents |
| --- | --- |
| `src/` | The website (React, TypeScript, Vite) |
| `examples/` | Python, SQL and WordPress examples with tests |
| `public/` | Static pages: labs, case studies, résumé, VYRA trust pages |
| `scripts/` | Build steps and tests |
| `docs/` | Evidence notes and publishing checklists. Old release notes are in `docs/archive/` |
| `commercial/` | Business-readiness templates for the VYRA product line |

## Evidence policy

Public demonstrations use synthetic data and are independent from private VYRA code. Projects are labeled public, private or client work. No clients, results, certifications or sales are invented.

Code is released under the [MIT License](LICENSE). © 2026 Alerson Morales.
