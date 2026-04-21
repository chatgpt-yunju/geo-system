import axios from 'axios'

const API_BASE = '/api/v1'

export const getDashboardData = async () => {
  const response = await axios.get(`${API_BASE}/dashboard/overview`)
  return response.data
}

export const getTrends = async (days: number = 30) => {
  const response = await axios.get(`${API_BASE}/dashboard/trends`, {
    params: { days }
  })
  return response.data
}

export const getRealtimeData = async () => {
  const response = await axios.get(`${API_BASE}/dashboard/realtime`)
  return response.data
}
