# LegalMind Frontend

Next.js 14 frontend application for the LegalMind AI courtroom simulator.

## Features

- 📤 Drag-and-drop case document upload
- 🎨 Courtroom-themed UI with judicial colors
- 📊 Real-time status polling
- 💬 Live courtroom chat with WebSocket
- 🎥 Embedded video player
- 📄 Embedded PDF viewer

## Getting Started

### Install Dependencies

```bash
npm install
```

### Run Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

### Build for Production

```bash
npm run build
npm start
```

## Project Structure

```
src/
├── app/              # Next.js app directory
│   ├── page.tsx      # Upload page
│   ├── chat/         # Courtroom chat page
│   ├── results/      # Results page
│   ├── layout.tsx    # Root layout
│   └── globals.css   # Global styles
├── components/       # React components
├── lib/             # Utilities and API clients
│   ├── api.ts       # API client
│   └── utils.ts     # Utility functions
└── types/           # TypeScript types
    └── index.ts     # Type definitions
```

## Environment Variables

Create a `.env.local` file:

```
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

## Technologies

- Next.js 14
- React 18
- TypeScript
- Tailwind CSS
- Axios
- React Dropzone
- Socket.IO Client
