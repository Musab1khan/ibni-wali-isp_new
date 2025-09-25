import { useState } from 'react'
import { Play, Pause, RotateCcw, Key } from 'lucide-react'

const Subscriptions = () => {
  const [selectedSubscription, setSelectedSubscription] = useState(null)

  const subscriptions = [
    {
      id: 1,
      customer_name: 'John Doe',
      package_name: 'Basic Plan',
      status: 'active',
      pppoe_username: 'john.doe',
      next_billing: '2024-02-15'
    },
    {
      id: 2,
      customer_name: 'Jane Smith',
      package_name: 'Premium Plan',
      status: 'suspended',
      pppoe_username: 'jane.smith',
      next_billing: '2024-02-20'
    },
    {
      id: 3,
      customer_name: 'Bob Johnson',
      package_name: 'Standard Plan',
      status: 'pending',
      pppoe_username: 'bob.johnson',
      next_billing: '2024-02-10'
    }
  ]

  const handleAction = async (action, subscriptionId) => {
    // Handle subscription actions
    console.log(`${action} subscription ${subscriptionId}`)
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Subscriptions</h1>
      </div>

      <div className="card">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Customer
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Package
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  PPPoE Username
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Next Billing
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {subscriptions.map((subscription) => (
                <tr key={subscription.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                    {subscription.customer_name}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {subscription.package_name}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                      subscription.status === 'active' ? 'bg-green-100 text-green-800' :
                      subscription.status === 'suspended' ? 'bg-red-100 text-red-800' :
                      'bg-yellow-100 text-yellow-800'
                    }`}>
                      {subscription.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {subscription.pppoe_username}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {subscription.next_billing}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <div className="flex items-center space-x-2">
                      {subscription.status === 'pending' && (
                        <button
                          onClick={() => handleAction('activate', subscription.id)}
                          className="text-green-600 hover:text-green-900"
                          title="Activate"
                        >
                          <Play className="w-4 h-4" />
                        </button>
                      )}
                      {subscription.status === 'active' && (
                        <button
                          onClick={() => handleAction('suspend', subscription.id)}
                          className="text-orange-600 hover:text-orange-900"
                          title="Suspend"
                        >
                          <Pause className="w-4 h-4" />
                        </button>
                      )}
                      {subscription.status === 'suspended' && (
                        <button
                          onClick={() => handleAction('reactivate', subscription.id)}
                          className="text-green-600 hover:text-green-900"
                          title="Reactivate"
                        >
                          <RotateCcw className="w-4 h-4" />
                        </button>
                      )}
                      <button
                        onClick={() => handleAction('changePassword', subscription.id)}
                        className="text-blue-600 hover:text-blue-900"
                        title="Change Password"
                      >
                        <Key className="w-4 h-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default Subscriptions