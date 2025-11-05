import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Accept': 'application/json' }
})

export async function uploadFile(file) {
  const form = new FormData()
  form.append('file', file)
  const resp = await api.post('/upload/', form, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
  return resp.data
}

export async function chat(docId, question) {
  const resp = await api.post('/chat/', { doc_id: docId, question })
  return resp.data
}

export default api
