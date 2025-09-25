import api from '../services/auth'

export const subscriptionService = {
  async getSubscriptions(params = {}) {
    const response = await api.get('/subscriptions', { params })
    return response.data
  },

  async getSubscription(id) {
    const response = await api.get(`/subscriptions/${id}`)
    return response.data
  },

  async createSubscription(data) {
    const response = await api.post('/subscriptions', data)
    return response.data
  },

  async updateSubscription(id, data) {
    const response = await api.put(`/subscriptions/${id}`, data)
    return response.data
  },

  async activateSubscription(id) {
    const response = await api.post(`/subscriptions/${id}/activate`)
    return response.data
  },

  async suspendSubscription(id) {
    const response = await api.post(`/subscriptions/${id}/suspend`)
    return response.data
  },

  async reactivateSubscription(id) {
    const response = await api.post(`/subscriptions/${id}/reactivate`)
    return response.data
  },

  async changeSubscriptionPassword(id, newPassword) {
    const response = await api.post(`/subscriptions/${id}/change-password`, {
      new_password: newPassword
    })
    return response.data
  },

  async getProvisioningStatus(id) {
    const response = await api.get(`/subscriptions/${id}/provisioning-status`)
    return response.data
  }
}