# PhishGuard

React-based user interface for PhishGuard, an ML-powered email analysis application.

## Technology

- React
- Vite
- JavaScript
- CSS

## Setup

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

The frontend is normally available at `http://localhost:5173`.

## Backend Requirement

The PhishGuard FastAPI backend must be running at `http://127.0.0.1:8000`.

The Vite development server proxies `/api` requests to the backend.

See the [main project README](../README.md) for complete installation, model training, API documentation and testing instructions.
