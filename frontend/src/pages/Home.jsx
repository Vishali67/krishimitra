import { Link } from 'react-router-dom'

const cards = [
  { to: '/crop',    emoji: '🌱', title: 'Crop Advisor',
    desc: 'Get the best crop for your soil and climate with AI explanation' },
  { to: '/yield',   emoji: '📊', title: 'Yield Predictor',
    desc: 'Forecast how much yield to expect before you plant' },
  { to: '/disease', emoji: '🔬', title: 'Disease Detector',
    desc: 'Upload a leaf photo to identify plant diseases instantly' },
  { to: '/fert',    emoji: '🧪', title: 'Fertilizer Advisor',
    desc: 'Know exactly which fertilizer your soil and crop needs' },
]

export default function Home() {
  return (
    <div>
      <div className="text-center mb-10">
        <h1 className="text-3xl font-bold text-green-800 mb-2">
          Welcome to KrishiMitra
        </h1>
        <p className="text-gray-500 text-sm">
          Your AI-powered farming companion — smarter decisions, better harvests
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {cards.map(c => (
          <Link
            key={c.to}
            to={c.to}
            className="bg-white border border-gray-200 rounded-xl p-5
                       hover:shadow-md hover:border-green-400 transition group"
          >
            <div className="text-3xl mb-3">{c.emoji}</div>
            <div className="font-semibold text-gray-800 group-hover:text-green-700
                            mb-1">{c.title}</div>
            <div className="text-sm text-gray-500">{c.desc}</div>
          </Link>
        ))}
      </div>
    </div>
  )
}