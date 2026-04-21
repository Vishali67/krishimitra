import { useState, useRef } from 'react'
import { detectDisease } from '../api'

export default function DiseasePage() {
  const [preview, setPreview] = useState(null)
  const [file,    setFile]    = useState(null)
  const [result,  setResult]  = useState(null)
  const [loading, setLoading] = useState(false)
  const [error,   setError]   = useState(null)
  const inputRef = useRef()

  const handleFile = e => {
    const f = e.target.files[0]
    if (!f) return
    setFile(f)
    setResult(null)
    setPreview(URL.createObjectURL(f))
  }

  const handleSubmit = async e => {
    e.preventDefault()
    if (!file) return
    setLoading(true); setError(null)
    try {
      const fd = new FormData()
      fd.append('file', file)
      const res = await detectDisease(fd)
      setResult(res.data)
    } catch(err) {
      setError(err.response?.data?.detail || 'Something went wrong')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h2 className="text-xl font-bold text-green-800 mb-1">🔬 Disease Detector</h2>
      <p className="text-sm text-gray-500 mb-6">
        Upload a leaf photo to detect plant diseases instantly
      </p>

      <form onSubmit={handleSubmit}
            className="bg-white border border-gray-200 rounded-xl p-6 mb-6">

        {/* Upload area */}
        <div
          onClick={() => inputRef.current.click()}
          className="border-2 border-dashed border-gray-300 rounded-xl p-8
                     text-center cursor-pointer hover:border-green-400 transition mb-4"
        >
          {preview
            ? <img src={preview} alt="preview"
                   className="max-h-48 mx-auto rounded-lg object-contain"/>
            : <div className="text-gray-400">
                <div className="text-4xl mb-2">📷</div>
                <div className="text-sm">Click to upload a leaf image</div>
                <div className="text-xs mt-1">JPG, PNG supported</div>
              </div>
          }
        </div>
        <input ref={inputRef} type="file" accept="image/*"
               onChange={handleFile} className="hidden"/>

        <button type="submit" disabled={loading || !file}
                className="w-full bg-green-700 text-white py-2 rounded-lg font-medium
                           hover:bg-green-800 disabled:opacity-50 transition">
          {loading ? 'Analysing...' : 'Detect Disease'}
        </button>
      </form>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700
                        rounded-xl p-4 text-sm mb-4">{error}</div>
      )}

      {result && (
        <div className="bg-white border border-green-200 rounded-xl p-6 space-y-4">

          <div className="flex items-center gap-3">
            <span className="text-3xl">{result.is_healthy ? '✅' : '⚠️'}</span>
            <div>
              <div className="font-bold text-lg text-gray-800">{result.disease}</div>
              <div className="text-sm text-gray-500">
                Plant: {result.plant} · Confidence: {result.confidence}%
              </div>
            </div>
          </div>

          {!result.is_healthy && (
            <div className="bg-amber-50 border border-amber-200 rounded-lg p-4">
              <div className="text-xs font-semibold text-amber-700 uppercase
                              tracking-wide mb-1">Treatment</div>
              <div className="text-sm text-amber-900">{result.treatment}</div>
              <div className="text-xs text-amber-600 mt-2">
                Severity: {result.severity}
              </div>
            </div>
          )}

          <div>
            <div className="text-xs font-semibold text-gray-500 uppercase
                            tracking-wide mb-2">Top 3 predictions</div>
            {result.top_3.map(([label, prob]) => (
              <div key={label} className="flex justify-between text-sm
                                          py-1 border-b border-gray-100 last:border-0">
                <span className="text-gray-700">{label.replace(/_/g,' ')}</span>
                <span className="text-gray-400">{prob}%</span>
              </div>
            ))}
          </div>

        </div>
      )}
    </div>
  )
}