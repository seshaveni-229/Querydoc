import React, { useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { uploadFile } from '../api'

export default function Upload({ onUploaded }) {
  const [status, setStatus] = useState(null)

  const onDrop = async (acceptedFiles) => {
    if (!acceptedFiles || acceptedFiles.length === 0) return
    const file = acceptedFiles[0]
    setStatus('uploading')
    try {
      const data = await uploadFile(file)
      setStatus('uploaded')
      if (onUploaded) onUploaded(data.doc_id)
    } catch (err) {
      console.error(err)
      setStatus('error')
    }
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({ onDrop })

  return (
    <div>
      <h2>Upload Document</h2>
      <div {...getRootProps()} className={`dropzone ${isDragActive ? 'active' : ''}`}>
        <input {...getInputProps()} />
        <p>Drag & drop a PDF, .txt, or .md file here, or click to select</p>
      </div>

      <div className="status">
        {status === 'uploading' && <em>Uploading...</em>}
        {status === 'uploaded' && <strong>Uploaded — document indexed</strong>}
        {status === 'error' && <span className="error">Upload failed</span>}
      </div>
    </div>
  )
}
