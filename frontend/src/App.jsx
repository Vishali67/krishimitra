import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom'
import Home        from './pages/Home'
import CropPage    from './pages/CropPage'
import YieldPage   from './pages/YieldPage'
import DiseasePage from './pages/DiseasePage'
import FertPage    from './pages/FertPage'

const nav = [
  { to: '/',        label: 'Home'        },
  { to: '/crop',    label: 'Crop Advisor' },
  { to: '/yield',   label: 'Yield'        },
  { to: '/disease', label: 'Disease'      },
  { to: '/fert',    label: 'Fertilizer'   },
]

export default function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-gray-50 text-gray-900">

        {/* Navbar */}
        <nav className="bg-green-700 text-white px-6 py-3 flex gap-6 items-center shadow">
          <span className="font-bold text-lg tracking-wide mr-4">🌾 KrishiMitra</span>
          {nav.map(n => (
            <NavLink
              key={n.to}
              to={n.to}
              end={n.to === '/'}
              className={({ isActive }) =>
                `text-sm font-medium px-3 py-1 rounded transition
                 ${isActive
                   ? 'bg-white text-green-800'
                   : 'hover:bg-green-600'}`
              }
            >
              {n.label}
            </NavLink>
          ))}
        </nav>

        {/* Page content */}
        <main className="max-w-3xl mx-auto px-4 py-8">
          <Routes>
            <Route path="/"        element={<Home />}        />
            <Route path="/crop"    element={<CropPage />}    />
            <Route path="/yield"   element={<YieldPage />}   />
            <Route path="/disease" element={<DiseasePage />} />
            <Route path="/fert"    element={<FertPage />}    />
          </Routes>
        </main>

      </div>
    </BrowserRouter>
  )
}