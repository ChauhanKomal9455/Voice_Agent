import { useState, useEffect } from 'react'
import { getCompanies, getCustomers, getCallLogs, triggerCampaign, resetCustomer } from './api'
import LeadCard from './components/LeadCard'
import CallLogTable from './components/CallLogTable'

export default function App() {
  const [companies, setCompanies] = useState([])
  const [selectedCompanyId, setSelectedCompanyId] = useState(null)
  const [selectedCompany, setSelectedCompany] = useState(null)
  const [customers, setCustomers] = useState([])
  const [callLogs, setCallLogs] = useState([])
  const [loading, setLoading] = useState(false)
  const [triggering, setTriggering] = useState(false)

  useEffect(() => {
    loadCompanies()
  }, [])

  useEffect(() => {
    if (selectedCompanyId) {
      loadCustomers()
      loadCallLogs()
      const interval = setInterval(() => {
        loadCustomers()
        loadCallLogs()
      }, 5000) // Poll every 5s
      return () => clearInterval(interval)
    }
  }, [selectedCompanyId])

  async function loadCompanies() {
    try {
      const res = await getCompanies()
      setCompanies(res.data)
      if (res.data.length > 0 && !selectedCompanyId) {
        setSelectedCompanyId(res.data[0].id)
        setSelectedCompany(res.data[0])
      }
    } catch (err) {
      console.error('Failed to load companies', err)
    }
  }

  async function loadCustomers() {
    if (!selectedCompanyId) return
    try {
      const res = await getCustomers(selectedCompanyId)
      setCustomers(res.data)
    } catch (err) {
      console.error('Failed to load customers', err)
    }
  }

  async function loadCallLogs() {
    if (!selectedCompanyId) return
    try {
      const res = await getCallLogs(selectedCompanyId)
      setCallLogs(res.data)
    } catch (err) {
      console.error('Failed to load call logs', err)
    }
  }

  async function handleTriggerCampaign() {
    if (!selectedCompanyId) return
    setTriggering(true)
    try {
      await triggerCampaign(selectedCompanyId)
      alert('Campaign triggered! Calls are being initiated.')
      setTimeout(loadCustomers, 2000)
    } catch (err) {
      console.error('Failed to trigger campaign', err)
      alert('Failed to trigger campaign. Check console.')
    } finally {
      setTriggering(false)
    }
  }

  async function handleResetCustomer(customerId) {
    try {
      await resetCustomer(customerId)
      await loadCustomers()
    } catch (err) {
      console.error('Failed to reset customer', err)
    }
  }

  function handleCompanyChange(e) {
    const companyId = e.target.value
    const company = companies.find((c) => c.id === companyId)
    setSelectedCompanyId(companyId)
    setSelectedCompany(company)
  }

  const pendingCount = customers.filter((c) => c.status === 'PENDING').length

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100">
      {/* Header */}
      <header className="bg-gray-900 border-b border-gray-800">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8">
          <h1 className="text-2xl font-bold">Voice Agent Orchestrator</h1>
          <p className="text-sm text-gray-400 mt-1">Multi-Tenant Lead Qualification</p>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        {/* Tenant Selector */}
        <div className="mb-8">
          <label className="block text-sm font-medium text-gray-400 mb-2">
            Select Company (Tenant)
          </label>
          <select
            value={selectedCompanyId || ''}
            onChange={handleCompanyChange}
            className="w-full max-w-md px-4 py-2 bg-gray-900 border border-gray-700 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          >
            {companies.map((company) => (
              <option key={company.id} value={company.id}>
                {company.name} — {company.industry}
              </option>
            ))}
          </select>
        </div>

        {selectedCompany && (
          <>
            {/* Company Info */}
            <div className="bg-gray-900 rounded-lg p-6 mb-8 border border-gray-800">
              <h2 className="text-xl font-semibold mb-2">{selectedCompany.name}</h2>
              <p className="text-sm text-gray-400 mb-4">{selectedCompany.industry}</p>
              <div className="bg-gray-800 rounded p-4 text-sm text-gray-300">
                <strong className="text-gray-200">AI Prompt Instructions:</strong>
                <p className="mt-2">{selectedCompany.prompt_instructions}</p>
              </div>
            </div>

            {/* Trigger Campaign */}
            <div className="mb-8">
              <button
                onClick={handleTriggerCampaign}
                disabled={triggering || pendingCount === 0}
                className="px-6 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white font-semibold rounded-lg shadow transition"
              >
                {triggering ? 'Triggering...' : `🚀 Trigger Campaign (${pendingCount} Pending)`}
              </button>
              {pendingCount === 0 && (
                <p className="text-sm text-gray-500 mt-2">
                  No pending leads. Reset some leads to test again.
                </p>
              )}
            </div>

            {/* Lead Directory */}
            <div className="mb-8">
              <h2 className="text-xl font-semibold mb-4">📋 Lead Directory</h2>
              {customers.length === 0 ? (
                <p className="text-gray-500">No leads found for this company.</p>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {customers.map((customer) => (
                    <LeadCard
                      key={customer.id}
                      customer={customer}
                      onReset={handleResetCustomer}
                    />
                  ))}
                </div>
              )}
            </div>

            {/* Call Logs */}
            <div>
              <h2 className="text-xl font-semibold mb-4">📞 Call Logs</h2>
              <div className="bg-gray-900 rounded-lg p-6 border border-gray-800">
                <CallLogTable logs={callLogs} />
              </div>
            </div>
          </>
        )}
      </main>
    </div>
  )
}
