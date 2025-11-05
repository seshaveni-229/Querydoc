# Frontend (React + Vite) notes

This folder is a placeholder for a React SPA that talks to the backend at http://localhost:8000.

Recommended quick start (Vite + React):

```powershell
cd d:/projects/querydoc/frontend
npm create vite@latest . -- --template react
npm install
npm install react-dropzone react-pdf
npm run dev
```

Key UI pieces to implement:
- File upload component: POST to `/api/upload/` with form-data file
- Chat UI: send JSON {doc_id, question} to `/api/chat/` and display the answer
- PDF viewer: show uploaded file with `react-pdf` and highlight source chunks (future)
