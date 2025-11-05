import React, { useState } from 'react'
import Upload from './components/Upload'
import Chat from './components/Chat'

export default function App() {
  const [docId, setDocId] = useState(null)

  return (
    <div className="container">
      <header>
        <h1>QueryDocs</h1>
        <p>Upload a document and chat with it (RAG scaffold)</p>
      </header>

      <main>
        <section className="panel">
          <Upload onUploaded={(id) => setDocId(id)} />
        </section>

        <section className="panel">
          <Chat docId={docId} />
        </section>
      </main>
    </div>
  )
}
