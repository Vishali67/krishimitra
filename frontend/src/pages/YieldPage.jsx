import { useState, useEffect } from 'react'
import { predictYield, getYieldCrops } from '../api'

export default function YieldPage() {
  const [form,    setForm]    = useState({
    area: 'India', crop: 'Rice', year: 2024,
    rainfall: 1200, pesticides: 50000, avg_temp: 25
  })
  const [crops,   setCrops]   = useState([])
  const [result,  setResult]  = useState(null)
  const [loading, setLoading] = useState(false)
  const [error,   setError]   = useState(null)

  useEffect(() => {
    getYieldCrops()
      .then(r => setCrops(r.data.available_crops))
      .catch(() => {})
  }, [])

  const handleChange = e => {
    const val = e.target.type === 'number' ? parseFloat(e.target.value) : e.target.value
    setForm(f => ({ ...f, [e.target.name]: val }))
  }

  const handleSubmit = async e => {
    e.preventDefault()
    setLoading(true); setError(null); setResult(null)
    try {
      const res = await predictYield(form)
      setResult(res.data)
    } catch(err) {
      setError(err.response?.data?.detail || 'Something went wrong')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h2 className="text-xl font-bold text-green-800 mb-1">📊 Yield Predictor</h2>
      <p className="text-sm text-gray-500 mb-6">
        Forecast expected yield before you plant
      </p>

      <form onSubmit={handleSubmit}
            className="bg-white border border-gray-200 rounded-xl p-6 mb-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-5">

          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Crop</label>
            <select name="crop" value={form.crop} onChange={handleChange}
                    className="w-full border border-gray-300 rounded-lg px-3 py-2
                               text-sm focus:outline-none focus:ring-2 focus:ring-green-400">
              {crops.length > 0
                ? crops.map(c => <option key={c}>{c}</option>)
                : ['Rice','Wheat','Maize','Potatoes','Soybeans'].map(c =>
                    <option key={c}>{c}</option>)
              }
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Area / Country</label>
            <input type="text" name="area" value={form.area} onChange={handleChange}
                   className="w-full border border-gray-300 rounded-lg px-3 py-2
                              text-sm focus:outline-none focus:ring-2 focus:ring-green-400"/>
          </div>

          {[
            { name:'year',       label:'Year',              step:1   },
            { name:'rainfall',   label:'Annual Rainfall (mm)', step:1 },
            { name:'pesticides', label:'Pesticides (tonnes)', step:1  },
            { name:'avg_temp',   label:'Avg Temperature (°C)', step:0.1},
          ].map(f => (
            <div key={f.name}>
              <label className="block text-xs font-medium text-gray-600 mb-1">{f.label}</label>
              <input type="number" name={f.name} value={form[f.name]}
                     onChange={handleChange} step={f.step} required
                     className="w-full border border-gray-300 rounded-lg px-3 py-2
                                text-sm focus:outline-none focus:ring-2 focus:ring-green-400"/>
            </div>
          ))}
        </div>

        <button type="submit" disabled={loading}
                className="w-full bg-green-700 text-white py-2 rounded-lg font-medium
                           hover:bg-green-800 disabled:opacity-50 transition">
          {loading ? 'Predicting...' : 'Predict Yield'}
        </button>
      </form>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700
                        rounded-xl p-4 text-sm">{error}</div>
      )}

      {result && (
        <div className="bg-white border border-green-200 rounded-xl p-6 text-center">
          <div className="text-4xl mb-3">📦</div>
          <div className="text-3xl font-bold text-green-800 mb-1">
            {result.predicted_yield.toLocaleString()} kg/ha
          </div>
          <div className="text-sm text-gray-500">
            Expected yield for {result.crop} in {result.area} ({result.year})
          </div>
        </div>
      )}
    </div>
  )
}