# LegalMind Frontend Documentation

Welcome to the comprehensive documentation for the LegalMind frontend application.

## 📖 Documentation Structure

This documentation is organized into focused sections for easy navigation:

### Core Documentation

1. **[Frontend Architecture](./01-FRONTEND-ARCHITECTURE-COMPLETE.md)** (In Progress)
   - Complete system architecture
   - Technology stack details
   - Page-by-page implementation
   - Component documentation
   - API and WebSocket integration
   - Styling and theming
   - Performance optimization
   - Deployment guides

2. **[Documentation Summary](./FRONTEND-DOCUMENTATION-SUMMARY.md)**
   - Quick overview of all documentation
   - Key features and highlights
   - Technology stack summary
   - Common issues and solutions

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ installed
- npm or yarn package manager
- Backend services running (API Gateway, Agent Orchestrator)

### Installation

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Copy environment variables
cp .env.example .env.local

# Edit .env.local with your backend URLs
# NEXT_PUBLIC_API_URL=http://localhost:8000
# NEXT_PUBLIC_WS_URL=ws://localhost:8003

# Start development server
npm run dev
```

The application will be available at `http://localhost:3000`

## 🏗️ Architecture Overview

The LegalMind frontend is built with:

- **Next.js 14**: React framework with App Router for file-based routing
- **TypeScript**: Type-safe development with enhanced IDE support
- **Tailwind CSS**: Utility-first styling with custom judicial theme
- **Axios**: HTTP client for REST API communication
- **Native WebSocket**: Real-time courtroom debate streaming

### Key Pages

| Route | Purpose | Features |
|-------|---------|----------|
| `/` | Landing page | Hero section, features, upload modal |
| `/upload` | Document upload | Drag-and-drop, validation, progress |
| `/chat/[sessionId]` | Live debate | WebSocket streaming, TTS, stage progress |
| `/results/[sessionId]` | Results | Video player, PDF viewer, downloads |

## 🎨 Design System

### Judicial Theme Colors

```css
/* Primary judicial colors */
--judicial-50: #f8f7f4;
--judicial-100: #edeae3;
--judicial-200: #d9d4c7;
--judicial-600: #8b7355;
--judicial-700: #6b5744;
--judicial-800: #4a3d2f;
--judicial-900: #2d2419;

/* Courtroom gold accent */
--courtroom-gold: #d4af37;
```

### Agent Role Colors

- **Judge**: Dark slate (#1e293b) - Authority and impartiality
- **Prosecutor**: Red (#b91c1c) - Accusation and prosecution
- **Defense**: Blue (#1d4ed8) - Defense and protection
- **Witness**: Green (#16a34a) - Testimony and evidence
- **Investigator**: Purple (#9333ea) - Investigation and analysis

## 📡 Communication

### HTTP API (via API Gateway)
- **Upload**: `POST /api/upload` - Upload case document
- **Status**: `GET /api/status/{sessionId}` - Get session status
- **Results**: `GET /api/results/{sessionId}` - Get video/PDF URLs
- **Trigger**: `POST /api/trigger-outputs/{sessionId}` - Trigger generation

### WebSocket (via Agent Orchestrator)
- **Connect**: `ws://localhost:8003/courtroom/{sessionId}`
- **Messages**: 
  - `agent_message`: New courtroom message
  - `status_update`: Stage/status changes
  - `error`: Error notifications

## 🔄 State Management

The application uses React hooks for state management:

- **useState**: Component-local state
- **useEffect**: Side effects and lifecycle
- **useRef**: DOM references and mutable values
- **useCallback**: Memoized callbacks

No global state management library is used, keeping the architecture simple and maintainable.

## 🧪 Testing

```bash
# Run unit tests
npm test

# Run tests in watch mode
npm test -- --watch

# Run tests with coverage
npm test -- --coverage

# Run E2E tests
npm run test:e2e
```

## 📦 Building and Deployment

### Development Build
```bash
npm run dev
```

### Production Build
```bash
npm run build
npm start
```

### Docker Build
```bash
docker build -t legalmind-frontend .
docker run -p 3000:3000 legalmind-frontend
```

### Vercel Deployment
```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel
```

## 🐛 Troubleshooting

### Common Issues

**1. WebSocket Connection Fails**
```
Error: WebSocket connection to 'ws://localhost:8003' failed
```
**Solution**: Ensure Agent Orchestrator is running on port 8003

**2. Upload Fails**
```
Error: Upload failed: 413 Payload Too Large
```
**Solution**: Check file size (max 10MB) and type (PDF, DOC, DOCX)

**3. Video/PDF Not Loading**
```
Error: Failed to load resource: net::ERR_BLOCKED_BY_CLIENT
```
**Solution**: Check CORS configuration and Cloud Storage permissions

### Debug Mode

Enable debug logging:
```typescript
// In lib/websocket-native.ts
const DEBUG = true;

// In lib/api.ts
axios.interceptors.request.use(request => {
  console.log('Starting Request', request);
  return request;
});
```

## 📚 Additional Resources

### Official Documentation
- [Next.js Docs](https://nextjs.org/docs)
- [React Docs](https://react.dev)
- [Tailwind CSS Docs](https://tailwindcss.com/docs)
- [TypeScript Docs](https://www.typescriptlang.org/docs)

### Backend Documentation
- [Backend Architecture](../backend-docs/README.md)
- [API Gateway](../backend-docs/02-api-gateway-COMPLETE.md)
- [Agent Orchestrator](../backend-docs/03-agent-orchestrator-COMPLETE.md)

### Project Documentation
- [Main README](../../README.md)
- [Deployment Guide](../DEPLOYMENT.md)
- [Spec Documentation](../../.kiro/specs/legalmind-courtroom-simulator/)

## 🤝 Contributing

### Code Style
- Use TypeScript for all new files
- Follow ESLint rules
- Use Prettier for formatting
- Write meaningful commit messages

### Component Guidelines
- Keep components small and focused
- Use TypeScript interfaces for props
- Add JSDoc comments for complex logic
- Include error boundaries

### Testing Guidelines
- Write tests for new features
- Maintain >80% code coverage
- Test edge cases and error states
- Use meaningful test descriptions

## 📞 Support

For questions or issues:
- Check the [Troubleshooting](#troubleshooting) section
- Review [Common Issues](./FRONTEND-DOCUMENTATION-SUMMARY.md#common-issues)
- Open an issue on GitHub
- Contact the development team

---

**Version**: 1.0.0  
**Last Updated**: 2025-01-27  
**Maintainer**: LegalMind Team
