import React, { useState, useEffect } from 'react'
import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet'
import { Chart as ChartJS, ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement } from 'chart.js'
import { Pie, Bar } from 'react-chartjs-2'
import 'leaflet/dist/leaflet.css'

ChartJS.register(ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement)

const API_URL = 'http://localhost:5000/api'

// Category colors
const CATEGORY_COLORS = {
  traffic: '#ef4444',
  road_conditions: '#f97316',
  public_transit: '#3b82f6',
  pedestrian_safety: '#8b5cf6',
  parking: '#06b6d4',
  other: '#6b7280'
}

const CATEGORY_LABELS = {
  traffic: 'Traffic & Congestion',
  road_conditions: 'Road Conditions',
  public_transit: 'Public Transit',
  pedestrian_safety: 'Pedestrian Safety',
  parking: 'Parking Issues',
  other: 'Other'
}

function App() {
  const [complaints, setComplaints] = useState([])
  const [stats, setStats] = useState(null)
  const [heatmapData, setHeatmapData] = useState([])
  const [newComplaint, setNewComplaint] = useState('')
  const [analysisResult, setAnalysisResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [submitting, setSubmitting] = useState(false)

  // Fetch data on mount
  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    setLoading(true)
    try {
      const [complaintsRes, statsRes, heatmapRes] = await Promise.all([
        fetch(`${API_URL}/complaints`),
        fetch(`${API_URL}/stats`),
        fetch(`${API_URL}/heatmap`)
      ])

      const complaintsData = await complaintsRes.json()
      const statsData = await statsRes.json()
      const heatmapDataRes = await heatmapRes.json()

      setComplaints(complaintsData.complaints || [])
      setStats(statsData)
      setHeatmapData(heatmapDataRes.data || [])
    } catch (error) {
      console.error('Error fetching data:', error)
    }
    setLoading(false)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!newComplaint.trim() || newComplaint.length < 10) return

    setSubmitting(true)
    try {
      const response = await fetch(`${API_URL}/complaints`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: newComplaint })
      })

      const data = await response.json()
      if (data.success) {
        setAnalysisResult(data.complaint.analysis)
        setNewComplaint('')
        fetchData() // Refresh data
      }
    } catch (error) {
      console.error('Error submitting complaint:', error)
    }
    setSubmitting(false)
  }

  const seedData = async () => {
    setLoading(true)
    try {
      await fetch(`${API_URL}/seed`, { method: 'POST' })
      fetchData()
    } catch (error) {
      console.error('Error seeding data:', error)
    }
  }

  // Chart data for categories
  const categoryChartData = stats?.by_category ? {
    labels: Object.keys(stats.by_category).map(k => CATEGORY_LABELS[k] || k),
    datasets: [{
      data: Object.values(stats.by_category),
      backgroundColor: Object.keys(stats.by_category).map(k => CATEGORY_COLORS[k] || '#6b7280'),
      borderWidth: 0
    }]
  } : null

  // Chart data for priorities
  const priorityChartData = stats?.by_priority ? {
    labels: ['High', 'Medium', 'Low'],
    datasets: [{
      label: 'Complaints',
      data: [stats.by_priority.high, stats.by_priority.medium, stats.by_priority.low],
      backgroundColor: ['#dc2626', '#d97706', '#16a34a']
    }]
  } : null

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <h1>🏙️ Citizen Voice</h1>
        <p>AI-Powered Urban Feedback Analysis for Sustainable Cities</p>
      </header>

      <div className="main-content">
        {/* Left Column */}
        <div>
          {/* Submit Complaint */}
          <div className="card">
            <div className="card-header">📝 Submit a Complaint</div>
            <div className="card-body">
              <form className="complaint-form" onSubmit={handleSubmit}>
                <textarea
                  value={newComplaint}
                  onChange={(e) => setNewComplaint(e.target.value)}
                  placeholder="Describe an urban issue in Lahore (e.g., traffic problems, road conditions, public transit, pedestrian safety)..."
                />
                <button type="submit" className="submit-btn" disabled={submitting || newComplaint.length < 10}>
                  {submitting ? 'Analyzing...' : 'Submit & Analyze'}
                </button>
              </form>

              {/* Analysis Result */}
              {analysisResult && (
                <div className="analysis-result">
                  <h4 style={{ marginBottom: '0.75rem', color: '#1e3a5f' }}>Analysis Result</h4>
                  <div className="analysis-grid">
                    <div className="analysis-item">
                      <label>Category</label>
                      <div className="value">{CATEGORY_LABELS[analysisResult.category.primary_category]}</div>
                    </div>
                    <div className="analysis-item">
                      <label>Sentiment</label>
                      <div className="value" style={{ textTransform: 'capitalize' }}>
                        {analysisResult.sentiment.sentiment}
                      </div>
                    </div>
                    <div className="analysis-item">
                      <label>Location</label>
                      <div className="value">
                        {analysisResult.location.locations.length > 0
                          ? analysisResult.location.locations.join(', ')
                          : 'Not detected'}
                      </div>
                    </div>
                    <div className="analysis-item">
                      <label>Priority</label>
                      <div className="value">
                        <span className={`priority-badge priority-${analysisResult.priority.level}`}>
                          {analysisResult.priority.level.toUpperCase()} ({analysisResult.priority.score})
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Stats */}
          <div className="card" style={{ marginTop: '1.5rem' }}>
            <div className="card-header">
              📊 Statistics
              {complaints.length === 0 && (
                <button onClick={seedData} style={{
                  marginLeft: 'auto',
                  background: '#2d5a87',
                  color: 'white',
                  border: 'none',
                  padding: '0.4rem 0.8rem',
                  borderRadius: '4px',
                  fontSize: '0.8rem',
                  cursor: 'pointer'
                }}>
                  Load Sample Data
                </button>
              )}
            </div>
            <div className="card-body">
              {loading ? (
                <div className="loading"><div className="spinner"></div></div>
              ) : stats?.total_complaints > 0 ? (
                <>
                  <div className="stats-grid">
                    <div className="stat-card">
                      <div className="number">{stats.total_complaints}</div>
                      <div className="label">Total</div>
                    </div>
                    <div className="stat-card">
                      <div className="number" style={{ color: '#dc2626' }}>{stats.by_priority?.high || 0}</div>
                      <div className="label">High Priority</div>
                    </div>
                    <div className="stat-card">
                      <div className="number" style={{ color: '#d97706' }}>{stats.by_priority?.medium || 0}</div>
                      <div className="label">Medium</div>
                    </div>
                    <div className="stat-card">
                      <div className="number" style={{ color: '#16a34a' }}>{stats.by_priority?.low || 0}</div>
                      <div className="label">Low</div>
                    </div>
                  </div>

                  {/* Charts */}
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginTop: '1rem' }}>
                    {categoryChartData && (
                      <div className="chart-container">
                        <Pie data={categoryChartData} options={{ plugins: { legend: { position: 'bottom', labels: { boxWidth: 12, font: { size: 10 } } } } }} />
                      </div>
                    )}
                    {priorityChartData && (
                      <div className="chart-container">
                        <Bar data={priorityChartData} options={{ plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true } } }} />
                      </div>
                    )}
                  </div>
                </>
              ) : (
                <div className="empty-state">
                  <p>No complaints yet. Submit one above or load sample data.</p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Right Column */}
        <div>
          {/* Map */}
          <div className="card">
            <div className="card-header">🗺️ Complaint Heatmap - Lahore</div>
            <div className="card-body" style={{ padding: 0 }}>
              <div className="map-container">
                <MapContainer
                  center={[31.5204, 74.3587]}
                  zoom={12}
                  style={{ height: '100%', width: '100%' }}
                >
                  <TileLayer
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                    attribution='&copy; OpenStreetMap contributors'
                  />
                  {heatmapData.map((point, idx) => (
                    <CircleMarker
                      key={idx}
                      center={[point.coordinates.lat, point.coordinates.lng]}
                      radius={10 + point.complaint_count * 3}
                      fillColor={CATEGORY_COLORS[point.top_category] || '#6b7280'}
                      color="#fff"
                      weight={2}
                      opacity={0.8}
                      fillOpacity={0.6}
                    >
                      <Popup>
                        <strong>{point.location}</strong><br />
                        Complaints: {point.complaint_count}<br />
                        Top Issue: {CATEGORY_LABELS[point.top_category]}<br />
                        Avg Priority: {point.avg_priority}
                      </Popup>
                    </CircleMarker>
                  ))}
                </MapContainer>
              </div>
            </div>
          </div>

          {/* Recent Complaints */}
          <div className="card" style={{ marginTop: '1.5rem' }}>
            <div className="card-header">📋 Recent Complaints</div>
            <div className="card-body" style={{ padding: 0 }}>
              {loading ? (
                <div className="loading"><div className="spinner"></div></div>
              ) : complaints.length > 0 ? (
                <div className="complaints-list">
                  {complaints.slice(0, 10).map((complaint) => (
                    <div key={complaint.id} className="complaint-item">
                      <div className="complaint-text">{complaint.text}</div>
                      <div className="complaint-meta">
                        <span className="category-tag">
                          {CATEGORY_LABELS[complaint.analysis.category.primary_category]}
                        </span>
                        <span className={`priority-badge priority-${complaint.analysis.priority.level}`}>
                          {complaint.analysis.priority.level}
                        </span>
                        {complaint.analysis.location.locations.length > 0 && (
                          <span>📍 {complaint.analysis.location.locations[0]}</span>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="empty-state">
                  <p>No complaints to display.</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="footer">
        <p>
          Built by <a href="https://github.com/abdullahasim19">Abdullah Asim</a> |
          AISS Program Portfolio Project |
          AI for Sustainable Societies
        </p>
      </footer>
    </div>
  )
}

export default App
