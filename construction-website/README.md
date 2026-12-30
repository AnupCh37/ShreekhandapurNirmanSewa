# Shreekhandapur Nirman Sewa Website

A responsive company website for Shreekhandapur Nirman Sewa, built with Next.js and React.

## Features

- Modern responsive pages for home, services, portfolio, about, and contact
- Project portfolio with an interactive Nepal map
- Optimized Next.js images and responsive layouts
- Mobile navigation and accessible focus states
- Project and contact information for the company

## Tech stack

- Next.js 16
- React 19
- Tailwind CSS 4
- Leaflet and React Leaflet
- ESLint 9

## Getting started

Use Node.js 20 or newer.

```bash
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## Available scripts

| Command | Description |
|---|---|
| `npm run dev` | Start the development server |
| `npm run build` | Generate a production build |
| `npm run start` | Serve the production build |
| `npm run lint` | Run the ESLint checks |

## Project structure

```text
app/
├── page.js          # Home page
├── about/           # Company and leadership
├── services/        # Construction services
├── portfolio/       # Project locations and gallery
├── contact/         # Contact details and inquiry form
└── globals.css      # Global styles

components/
├── MainHeader.js    # Desktop and mobile navigation
└── PortfolioMap.jsx # Interactive Leaflet portfolio map

public/images/
├── logo.png
├── portfolio/
├── services/
└── team/
```

## Contact form

The current contact form is a client-side interface and does not send messages to a server. Connect `app/contact/page.js` to an API route or a form provider such as Formspree before production use.

## Production build

```bash
npm run build
npm run start
```

The build can be deployed to a Next.js-compatible host such as Vercel or your own Node.js server.
