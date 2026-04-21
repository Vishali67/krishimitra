import { useState, useEffect } from 'react'
import { recommendFert, getFertOptions } from '../api'

export default function FertPage() {
  const [form,    setForm]    = useState({
    temperature: 26, humidity: 52, moisture: 38,
    soil_type: 'Sandy', crop_type: 'Maize',
    nitrogen: 37, potassium: 0, phosphorous: 0
  })
  const [options, setOptions] = useState({ soil_types: [], crop_types: [] })
  const [result,  setResult]  = useState(null)
  const [loading, setLoading] = useState(false)
  const [error,   setError]   = useState(null)

  useEffect(() => {
    getFertOptions()
      .then(r => setOptions(r.data))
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
      const res = await recommendFert(form)
      setResult(res.data)
    } catch(err) {
      setError(err.response?.data?.detail || 'Something went wrong')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h2 className="text-xl font-bold text-green-800 mb-1">🧪 Fertilizer Advisor</h2>
      <p className="text-sm text-gray-500 mb-6">
        Get precise fertilizer recommendations based on your soil and crop
      </p>

      <form onSubmit={handleSubmit}
            className="bg-white border border-gray-200 rounded-xl p-6 mb-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-5">

          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Soil type</label>
            <select name="soil_type" value={form.soil_type} onChange={handleChange}
                    className="w-full border border-gray-300 rounded-lg px-3 py-2
                               text-sm focus:outline-none focus:ring-2 focus:ring-green-400">
              {(options.soil_types.length > 0
                ? options.soil_types
                : ['Sandy','Loamy','Clayey','Black','Red']
              ).map(s => <option key={s}>{s}</option>)}
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Crop type</label>
            <select name="crop_type" value={form.crop_type} onChange={handleChange}
                    className="w-full border border-gray-300 rounded-lg px-3 py-2
                               text-sm focus:outline-none focus:ring-2 focus:ring-green-400">
              {(options.crop_types.length > 0
                ? options.crop_types
                : ['Maize','Wheat','Cotton','Rice','Sugarcane']
              ).map(c => <option key={c}>{c}</option>)}
            </select>
          </div>

          {[
            { name:'temperature',  label:'Temperature (°C)', step:0.1 },
            { name:'humidity',     label:'Humidity (%)',      step:0.1 },
            { name:'moisture',     label:'Soil moisture (%)', step:0.1 },
            { name:'nitrogen',     label:'Nitrogen (kg/ha)',  step:1   },
            { name:'potassium',    label:'Potassium (kg/ha)', step:1   },
            { name:'phosphorous',  label:'Phosphorous (kg/ha)', step:1 },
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
          {loading ? 'Analysing...' : 'Get Recommendation'}
        </button>
      </form>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700
                        rounded-xl p-4 text-sm">{error}</div>
      )}

      {result && (
        <div className="bg-white border border-green-200 rounded-xl p-6 space-y-4">
          <div className="text-center">
            <div className="text-4xl mb-2">🧪</div>
            <div className="text-2xl font-bold text-green-800">
              {result.recommended_fertilizer}
            </div>
            <div className="text-sm text-gray-500 mt-1">Recommended fertilizer</div>
          </div>

          <div>
            <div className="text-xs font-semibold text-gray-500 uppercase
                            tracking-wide mb-2">Top 3 options</div>
            {result.top_3.map(([fert, prob]) => (
              <div key={fert} className="flex items-center gap-3 mb-2">
                <span className="text-sm flex-1">{fert}</span>
                <div className="flex-1 bg-gray-100 rounded-full h-2">
                  <div className="bg-green-500 h-2 rounded-full"
                       style={{ width: `${prob}%` }}/>
                </div>
                <span className="text-xs text-gray-500 w-12 text-right">{prob}%</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}