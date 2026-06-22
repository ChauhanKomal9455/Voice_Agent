import axios from 'axios'

const BASE_URL = import.meta.env.VITE_API_URL || ''

const api = axios.create({
  baseURL: BASE_URL,
})

export const getCompanies = () => api.get('/api/companies/')
export const getCompany = (id) => api.get(`/api/companies/${id}`)
export const getCustomers = (companyId) => api.get(`/api/customers/?company_id=${companyId}`)
export const getCallLogs = (companyId) => api.get(`/api/call-logs/?company_id=${companyId}`)
export const triggerCampaign = (companyId) =>
  api.post('/api/campaigns/trigger', { company_id: companyId })
export const resetCustomer = (customerId) =>
  api.post(`/api/customers/${customerId}/reset`)
