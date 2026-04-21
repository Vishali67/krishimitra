import { useState } from 'react'
import { recommendCrop } from '../api'

const fields = [
  { name: 'N',           label: 'Nitrogen (N)',     min: 0,   max: 140, step: 1   },
  { name: 'P',           label: 'Phosphorous (P)',  min: 0,   max: 145, step: 1   },
  { name: 'K',           label: 'Potassium (K)',    min: 0,   max: 205, step: 1   },
  { name: 'temperature', label: 'Temperature (°C)', min: 0,   max: 50,  step: 0.1 },
  { name: 'humidity',    label: 'Humidity (%)',     min: 0,   max: 100, step: 0.1 },
  { name: 'ph',          label: 'Soil pH',          min: 0,   max: 14,  step: 0.1 },
  { name: 'rainfall',    label: 'Rainfall (mm)',    min: 0,   max: 300, step: 0.1 },
]

const defaults = { N:90, P:42, K:43, temperature:20.8, humidity:82, ph:6.5, rainfall:202.9 }

export default function CropPage() {
  const [form,    setForm]    = useState(defaults)
  const [result,  setResult]  = useState(null)
  const [loading, setLoading] = useState(false)
  const [error,   setError]   = useState(null)

  const handleChange = e => setForm(f => ({ ...f, [e.target.name]: parseFloat(e.target.value) }))

  const handleSubmit = async e => {
    e.preventDefault()
    setLoading(true); setError(null); setResult(null)
    try {
      const res = await recommendCrop(form)
      setResult(res.data)
    } catch(err) {
      setError(err.response?.data?.detail || 'Something went wrong')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h2 className="text-xl font-bold text-green-800 mb-1">🌱 Crop Advisor</h2>
      <p className="text-sm text-gray-500 mb-6">
        Enter your soil and climate values to get a crop recommendation
      </p>

      <form onSubmit={handleSubmit}
            className="bg-white border border-gray-200 rounded-xl p-6 mb-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-5">
          {fields.map(f => (
            <div key={f.name}>
              <label className="block text-xs font-medium text-gray-600 mb-1">
                {f.label}
              </label>
              <input
                type="number"
                name={f.name}
                value={form[f.name]}
                onChange={handleChange}
                min={f.min} max={f.max} step={f.step}
                required
                className="w-full border border-gray-300 rounded-lg px-3 py-2
                           text-sm focus:outline-none focus:ring-2 focus:ring-green-400"
              />
            </div>
          ))}
        </div>
        <button
          type="submit"
          disabled={loading}
          className="w-full bg-green-700 text-white py-2 rounded-lg font-medium
                     hover:bg-green-800 disabled:opacity-50 transition"
        >
          {loading ? 'Analysing...' : 'Get Recommendation'}
        </button>
      </form>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700
                        rounded-xl p-4 text-sm mb-4">{error}</div>
      )}

      {result && (
        <div className="bg-white border border-green-200 rounded-xl p-6 space-y-5">

          {/* Main recommendation */}
          <div className="text-center">
            <div className="text-4xl mb-2">🌾</div>
            <div className="text-2xl font-bold text-green-800 capitalize">
              {result.recommended_crop}
            </div>
            <div className="text-sm text-gray-500 mt-1">
              Confidence: {result.confidence}%
            </div>
          </div>

          {/* Top 3 */}
          <div>
            <div className="text-xs font-semibold text-gray-500 uppercase
                            tracking-wide mb-2">Top 3 crops</div>
            <div className="space-y-2">
              {result.top_3.map(([crop, prob], i) => (
                <div key={crop} className="flex items-center gap-3">
                  <span className="text-xs text-gray-400 w-4">{i+1}</span>
                  <span className="text-sm capitalize flex-1">{crop}</span>
                  <div className="flex-1 bg-gray-100 rounded-full h-2">
                    <div
                      className="bg-green-500 h-2 rounded-full"
                      style={{ width: `${prob}%` }}
                    />
                  </div>
                  <span className="text-xs text-gray-500 w-12 text-right">
                    {prob}%
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* SHAP reasons */}
          <div>
            <div className="text-xs font-semibold text-gray-500 uppercase
                            tracking-wide mb-2">Why this crop? (AI explanation)</div>
            <div className="space-y-1">
              {result.top_reasons.map(([feat, dir]) => (
                <div key={feat}
                     className="flex items-center justify-between text-sm
                                bg-gray-50 rounded-lg px-3 py-2">
                  <span className="font-medium capitalize">{feat}</span>
                  <span className={`text-xs font-medium px-2 py-0.5 rounded-full
                    ${dir === 'high'
                      ? 'bg-green-100 text-green-700'
                      : 'bg-orange-100 text-orange-700'}`}>
                    {dir} impact
                  </span>
                </div>
              ))}
            </div>
          </div>

        </div>
      )}
    </div>
  )
}