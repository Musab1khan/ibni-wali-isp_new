import { Save, Bell, Mail, Shield, CreditCard } from 'lucide-react'
import { useState } from 'react'

const Settings = () => {
  const [activeTab, setActiveTab] = useState('general')

  const tabs = [
    { id: 'general', name: 'General', icon: Save },
    { id: 'notifications', name: 'Notifications', icon: Bell },
    { id: 'email', name: 'Email', icon: Mail },
    { id: 'security', name: 'Security', icon: Shield },
    { id: 'billing', name: 'Billing', icon: CreditCard }
  ]

  const renderTabContent = () => {
    switch (activeTab) {
      case 'general':
        return (
          <div className="space-y-6">
            <div>
              <h3 className="text-lg font-medium text-gray-900 mb-4">Company Information</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="form-label">Company Name</label>
                  <input type="text" className="form-input" defaultValue="Ibni Wali ISP" />
                </div>
                <div>
                  <label className="form-label">Email</label>
                  <input type="email" className="form-input" defaultValue="admin@ibniwali.com" />
                </div>
                <div>
                  <label className="form-label">Phone</label>
                  <input type="tel" className="form-input" defaultValue="+1 (555) 123-4567" />
                </div>
                <div>
                  <label className="form-label">Address</label>
                  <input type="text" className="form-input" defaultValue="123 Main St, City, State" />
                </div>
              </div>
            </div>
          </div>
        )
      case 'notifications':
        return (
          <div className="space-y-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Notification Settings</h3>
            <div className="space-y-4">
              <div className="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
                <div>
                  <h4 className="font-medium text-gray-900">Email Notifications</h4>
                  <p className="text-sm text-gray-500">Receive notifications via email</p>
                </div>
                <input type="checkbox" className="w-5 h-5 text-primary-600 rounded" defaultChecked />
              </div>
              <div className="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
                <div>
                  <h4 className="font-medium text-gray-900">SMS Notifications</h4>
                  <p className="text-sm text-gray-500">Receive notifications via SMS</p>
                </div>
                <input type="checkbox" className="w-5 h-5 text-primary-600 rounded" />
              </div>
            </div>
          </div>
        )
      case 'email':
        return (
          <div className="space-y-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Email Configuration</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="form-label">SMTP Host</label>
                <input type="text" className="form-input" placeholder="smtp.gmail.com" />
              </div>
              <div>
                <label className="form-label">SMTP Port</label>
                <input type="number" className="form-input" placeholder="587" />
              </div>
              <div>
                <label className="form-label">Username</label>
                <input type="text" className="form-input" placeholder="your-email@gmail.com" />
              </div>
              <div>
                <label className="form-label">Password</label>
                <input type="password" className="form-input" />
              </div>
            </div>
          </div>
        )
      case 'security':
        return (
          <div className="space-y-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Security Settings</h3>
            <div className="space-y-4">
              <div>
                <label className="form-label">Password Minimum Length</label>
                <input type="number" className="form-input" defaultValue="8" />
              </div>
              <div>
                <label className="form-label">Session Timeout (minutes)</label>
                <input type="number" className="form-input" defaultValue="30" />
              </div>
              <div className="flex items-center space-x-2">
                <input type="checkbox" id="twoFactor" className="w-5 h-5 text-primary-600 rounded" />
                <label htmlFor="twoFactor" className="text-sm font-medium text-gray-700">
                  Enable Two-Factor Authentication
                </label>
              </div>
            </div>
          </div>
        )
      case 'billing':
        return (
          <div className="space-y-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">Billing Settings</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="form-label">Currency</label>
                <select className="form-input">
                  <option value="USD">USD</option>
                  <option value="EUR">EUR</option>
                  <option value="GBP">GBP</option>
                </select>
              </div>
              <div>
                <label className="form-label">Tax Rate (%)</label>
                <input type="number" className="form-input" defaultValue="0" step="0.01" />
              </div>
              <div>
                <label className="form-label">Late Fee (%)</label>
                <input type="number" className="form-input" defaultValue="5" step="0.01" />
              </div>
              <div>
                <label className="form-label">Grace Period (days)</label>
                <input type="number" className="form-input" defaultValue="7" />
              </div>
            </div>
          </div>
        )
      default:
        return null
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Settings</h1>

      <div className="flex flex-col lg:flex-row gap-6">
        {/* Sidebar */}
        <div className="lg:w-64">
          <div className="card">
            <nav className="space-y-2">
              {tabs.map((tab) => {
                const Icon = tab.icon
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`w-full flex items-center space-x-3 px-4 py-2 text-sm font-medium rounded-lg transition-colors duration-200 ${
                      activeTab === tab.id
                        ? 'bg-primary-50 text-primary-700'
                        : 'text-gray-700 hover:bg-gray-100'
                    }`}
                  >
                    <Icon className="w-5 h-5" />
                    <span>{tab.name}</span>
                  </button>
                )
              })}
            </nav>
          </div>
        </div>

        {/* Content */}
        <div className="flex-1">
          <div className="card">
            {renderTabContent()}
            
            <div className="mt-8 pt-6 border-t border-gray-200">
              <button className="btn-primary flex items-center space-x-2">
                <Save className="w-4 h-4" />
                <span>Save Changes</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Settings