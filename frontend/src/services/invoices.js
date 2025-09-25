import api from '../services/auth'

export const invoiceService = {
  async getInvoices(params = {}) {
    const response = await api.get('/invoices', { params })
    return response.data
  },

  async generateInvoices() {
    const response = await api.post('/invoices/generate')
    return response.data
  },

  async recordPayment(invoiceId, data) {
    const response = await api.post(`/invoices/${invoiceId}/record-payment`, data)
    return response.data
  }
}