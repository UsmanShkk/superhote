# Airbnb Chatbot - Frontend

React + Vite frontend application for the Airbnb Chatbot.

## Prerequisites

- Node.js 18 or higher
- npm (Node Package Manager) or yarn

## Setup Instructions

### 1. Navigate to Frontend Directory

```bash
cd frontend
```

### 2. Install Dependencies

```bash
npm install
```

### 3. Environment Configuration

Make sure the backend API URL is configured correctly in your API configuration file (`src/api.js`). The default is typically `http://localhost:8000`.

### 4. Run Development Server

```bash
npm run dev
```

The application will start and you can access it at the URL shown in the terminal (usually `http://localhost:5173`).

## Available Scripts

- **`npm run dev`** - Start development server with hot reload
- **`npm run build`** - Build the application for production
- **`npm run preview`** - Preview the production build locally
- **`npm run lint`** - Run ESLint to check code quality

## Project Structure

```
frontend/
├── src/
│   ├── AdminPage.jsx    # Admin interface for managing properties
│   ├── Chatbot.jsx     # Chatbot interface for guests
│   ├── api.js          # API client configuration
│   ├── App.jsx         # Main app component
│   └── main.jsx        # Application entry point
├── public/             # Static assets
├── package.json        # Dependencies and scripts
└── vite.config.js      # Vite configuration
```

## Features

- **Admin Page**: Manage properties and knowledge base
- **Chatbot Interface**: Guest-facing chatbot for property inquiries
- **React Router**: Navigation between admin and chatbot views

## Development

The frontend uses:
- **React 19** - UI library
- **Vite** - Build tool and dev server
- **React Router DOM** - Client-side routing
- **ESLint** - Code linting

## Building for Production

```bash
npm run build
```

The production build will be created in the `dist/` directory.

## Troubleshooting

- If `npm install` fails, try deleting `node_modules` and `package-lock.json`, then run `npm install` again
- Make sure the backend server is running before using the frontend
- Check browser console for any API connection errors
