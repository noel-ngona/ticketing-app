# AI Ticketing

A customer support ticketing system built with **FastAPI** and **Next.js** using Clean Architecture.

## Stack

- **API** — FastAPI, Python 3.12, Uvicorn, Pydantic v2
- **Web** — Next.js 16, React 19, TypeScript, Tailwind CSS v4

## Structure

```
apps/
├── api/   # FastAPI
└── web/   # Next.js
```

## Running locally

```bash
# API
cd apps/api
uvicorn main:app --reload   # http://localhost:8000

# Web
cd apps/web
npm run dev                 # http://localhost:3000
```
