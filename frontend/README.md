# Cleveland-Cliffs Order Hold Enrichment - Frontend

React + TypeScript + Vite frontend for the Cleveland-Cliffs Order Hold Enrichment System.

## Tech Stack

- **React 18.3** - UI framework
- **TypeScript 5.6** - Type safety
- **Vite 6.0** - Build tool and dev server
- **TailwindCSS 3.4** - Utility-first CSS framework
- **React Router 6.28** - Client-side routing
- **Biome** - Fast linter and formatter

## Prerequisites

- Node.js 18+ and npm 9+

## Setup

```bash
# Install dependencies
npm install

# Start development server (requires backend running on port 9000)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint and format
npm run lint
```

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   └── auth/
│   │       ├── LoginPage.tsx       # Login form matching wireframe
│   │       └── RequireAuth.tsx     # Route guard for protected routes
│   ├── lib/
│   │   ├── auth-context.tsx        # Auth state provider with useAuth hook
│   │   └── utils.ts                # Utility functions (cn, formatters, badge colors)
│   ├── services/
│   │   └── api.ts                  # Centralized API client with auth headers
│   ├── App.tsx                     # Router and route definitions
│   ├── main.tsx                    # Entry point
│   ├── index.css                   # Global styles with Tailwind directives
│   └── vite-env.d.ts               # Vite type definitions
├── public/                         # Static assets
├── index.html                      # HTML entry point
├── package.json                    # Dependencies and scripts
├── tsconfig.json                   # TypeScript configuration
├── vite.config.ts                  # Vite configuration with proxy
├── tailwind.config.js              # Tailwind configuration
└── postcss.config.js               # PostCSS configuration
```

## Configuration

### Environment Variables

Create a `.env` file (optional - uses proxy by default):

```bash
# Leave empty to use Vite proxy (recommended for local development)
VITE_API_URL=
```

### API Integration

The API client automatically:
- Reads configuration from `../shared_config.json`
- Uses Vite proxy to forward `/api` requests to backend on port 9000
- Attaches `Authorization: Bearer {token}` header to authenticated requests
- Redirects to `/login` on 401 responses
- Stores auth token in localStorage under key `auth_token`

## Authentication Flow

1. User submits login form with username/password
2. AuthProvider calls POST `/api/v1/auth/login`
3. Backend returns `{ access_token, token_type, user: { user_id, username, role } }`
4. Token stored in localStorage, user state updated
5. All subsequent API calls include `Authorization: Bearer {token}` header
6. On 401 response, token cleared and user redirected to `/login`

### Default Credentials (Development)

- **Username:** `admin@example.com`
- **Password:** `admin123`

Additional test users:
- `operator@example.com` / `operator123`
- `steward@example.com` / `steward123`
- `auditor@example.com` / `auditor123`
- `support@example.com` / `support123`

## Design Fidelity

The frontend implements exact pixel-perfect fidelity to HTML wireframe designs:

- **Colors:** Exact hex values from wireframes (#1a2332, #2d3e50, #2563eb, etc.)
- **Typography:** Inter font family with exact sizes and weights
- **Spacing:** Precise padding, margin, and gap values
- **Layout:** Exact component structure and grid layouts
- **Content:** Verbatim text from wireframes

## Available Routes

- `/login` - Public login page
- `/dashboard` - Protected dashboard (placeholder, implemented in Task 9)
- `/` - Redirects to `/login`

## Development Notes

### TypeScript Configuration

- `noUnusedLocals: false` - Relaxed for generated code
- `noUnusedParameters: false` - Relaxed for generated code
- Path alias `@/*` maps to `./src/*`

### Mandatory Files

These files MUST exist for the build to succeed:
- `src/vite-env.d.ts` - Vite client type reference
- `src/index.css` - Tailwind directives
- `src/lib/utils.ts` - Shared utilities
- `tailwind.config.js`, `postcss.config.js` - Tailwind setup

### Linting

Uses Biome instead of ESLint/Prettier for faster performance:

```bash
npm run lint
```

## Backend Integration

The frontend expects the backend API to be available at:
- Development: `http://localhost:9000/api/v1` (via Vite proxy)
- Production: Configure `VITE_API_URL` environment variable

### API Endpoints Used

- `POST /api/v1/auth/login` - Authentication
- Additional endpoints will be integrated in Tasks 9-12

## Next Steps

- Task 8: Layout and Navigation components (Sidebar, Header)
- Task 9: Dashboard and Run List pages
- Task 10: Run Detail and Exception Queue pages
- Task 11: Record Trace and Audit Lineage pages
- Task 12: Stewardship Summary and complete routing

## Troubleshooting

### Build fails with "Cannot find module"
- Ensure all dependencies installed: `npm install`
- Check `src/vite-env.d.ts` exists with `/// <reference types="vite/client" />`

### Styles not appearing
- Verify `tailwind.config.js` and `postcss.config.js` exist
- Check `src/index.css` has `@tailwind` directives
- Ensure `src/main.tsx` imports `./index.css`

### API calls return 404
- Verify backend is running on port 9000
- Check Vite proxy configuration in `vite.config.ts`
- Confirm `shared_config.json` exists at project root

### Login fails
- Verify backend seed data has been run
- Check default credentials match backend seed script
- Inspect browser console for API errors
