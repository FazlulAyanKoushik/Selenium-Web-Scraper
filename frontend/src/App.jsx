import { useState, useEffect } from 'react'
import { Search, Loader2, MapPin, RefreshCw } from 'lucide-react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

function App() {
  const [restaurantName, setRestaurantName] = useState('')
  const [jobs, setJobs] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const fetchJobs = async () => {
    try {
      const response = await fetch(`${API_URL}/jobs`)
      if (response.ok) {
        const data = await response.json()
        setJobs(data)
      }
    } catch (err) {
      console.error('Failed to fetch jobs', err)
    }
  }

  useEffect(() => {
    fetchJobs()
    const interval = setInterval(fetchJobs, 5000)
    return () => clearInterval(interval)
  }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!restaurantName.trim()) return

    setLoading(true)
    setError(null)
    
    try {
      const response = await fetch(`${API_URL}/scrape`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ restaurant_name: restaurantName })
      })
      
      if (!response.ok) throw new Error('Failed to start scraping job')
      
      setRestaurantName('')
      fetchJobs()
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto p-6">
      <header className="mb-12 text-center mt-10">
        <h1 className="text-4xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-emerald-400 mb-4 flex items-center justify-center gap-3">
          <MapPin size={40} className="text-blue-400" />
          MenuMapper AI
        </h1>
        <p className="text-slate-400 text-lg">Extract restaurant menus from Google Maps automatically</p>
      </header>

      <div className="bg-slate-800 rounded-2xl shadow-xl p-8 mb-8 border border-slate-700">
        <form onSubmit={handleSubmit} className="flex gap-4">
          <div className="relative flex-1">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400" size={20} />
            <input
              type="text"
              value={restaurantName}
              onChange={(e) => setRestaurantName(e.target.value)}
              placeholder="Enter restaurant name and location (e.g. 'McDonalds New York')"
              className="w-full bg-slate-900 border border-slate-600 rounded-xl py-4 pl-12 pr-4 text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all"
            />
          </div>
          <button
            type="submit"
            disabled={loading || !restaurantName.trim()}
            className="bg-blue-600 hover:bg-blue-700 disabled:bg-slate-700 disabled:text-slate-500 text-white font-semibold py-4 px-8 rounded-xl transition-all flex items-center gap-2"
          >
            {loading ? <Loader2 className="animate-spin" size={20} /> : 'Extract Menu'}
          </button>
        </form>
        {error && <p className="text-red-400 mt-4">{error}</p>}
      </div>

      <div className="space-y-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-2xl font-bold text-white">Recent Extractions</h2>
          <button onClick={fetchJobs} className="text-slate-400 hover:text-white transition-colors">
            <RefreshCw size={20} />
          </button>
        </div>
        
        {jobs.length === 0 ? (
          <div className="text-center py-12 text-slate-500 bg-slate-800/50 rounded-xl border border-slate-700/50">
            No extraction jobs yet. Try adding one above!
          </div>
        ) : (
          jobs.map((job) => (
            <div key={job.id} className="bg-slate-800 rounded-xl p-6 border border-slate-700 shadow-lg hover:border-slate-600 transition-colors">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-xl font-bold text-white flex items-center gap-2">
                  {job.restaurant_name}
                </h3>
                <span className={`px-3 py-1 rounded-full text-sm font-medium
                  ${job.status === 'completed' ? 'bg-emerald-500/20 text-emerald-400' : ''}
                  ${job.status === 'pending' ? 'bg-blue-500/20 text-blue-400 animate-pulse' : ''}
                  ${job.status === 'failed' ? 'bg-red-500/20 text-red-400' : ''}
                `}>
                  {job.status.charAt(0).toUpperCase() + job.status.slice(1)}
                </span>
              </div>
              
              {job.status === 'completed' && job.data && (() => {
                const jobData = JSON.parse(job.data);
                const menu = jobData.structured_menu;
                
                if (menu && menu.length > 0) {
                  // Group by section
                  const sections = menu.reduce((acc, item) => {
                    const section = item.section || 'General';
                    if (!acc[section]) acc[section] = [];
                    acc[section].push(item);
                    return acc;
                  }, {});

                  return (
                    <div className="mt-6 space-y-8">
                      {Object.entries(sections).map(([sectionName, items]) => (
                        <div key={sectionName} className="space-y-4">
                          <h4 className="text-lg font-bold text-emerald-400 border-b border-emerald-500/20 pb-2">
                            {sectionName}
                          </h4>
                          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            {items.map((item, idx) => (
                              <div key={idx} className="bg-slate-900/50 p-4 rounded-xl border border-slate-700/50 hover:bg-slate-900 transition-colors">
                                <div className="flex justify-between items-start gap-4 mb-1">
                                  <span className="font-semibold text-white">{item.name}</span>
                                  <span className="text-emerald-400 font-mono whitespace-nowrap">{item.price !== 'N/A' ? item.price : ''}</span>
                                </div>
                                {item.description && (
                                  <p className="text-slate-400 text-sm line-clamp-2">{item.description}</p>
                                )}
                              </div>
                            ))}
                          </div>
                        </div>
                      ))}
                    </div>
                  );
                }

                return (
                  <div className="mt-4 bg-slate-900 rounded-lg p-4 max-h-96 overflow-y-auto whitespace-pre-wrap text-slate-300 font-mono text-sm border border-slate-700">
                    {jobData.extracted_data || 'No data extracted'}
                  </div>
                );
              })()}
              
              {job.status === 'failed' && job.data && (
                <div className="mt-4 bg-red-900/20 border border-red-500/20 text-red-400 rounded-lg p-4">
                  {JSON.parse(job.data).error || 'Unknown error occurred'}
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  )
}

export default App
