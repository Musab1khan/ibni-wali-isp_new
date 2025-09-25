import { useQuery } from 'react-query'
import { useAuth } from '../hooks/useAuth'
import { customerService } from '../services/customers'
import { subscriptionService } from '../services/subscriptions'
import { invoiceService } from '../services/invoices'
import {
  Users,
  Package,
  CreditCard,
  TrendingUp,
  DollarSign,
  Activity
} from 'lucide-react'

const Dashboard = () => {
  const { user } = useAuth()

  // Fetch dashboard data
  const { data: customers } = useQuery('customers', () => customerService.getCustomers())
  const { data: subscriptions } = useQuery('subscriptions', () => subscriptionService.getSubscriptions())
  const { data: invoices } = useQuery('invoices', () => invoiceService.getInvoices())

  // Calculate metrics
  const totalCustomers = customers?.length || 0
  const activeSubscriptions = subscriptions?.filter(s => s.status === 'active').length || 0
  const totalRevenue = invoices?.reduce((sum, inv) => sum + (inv.total_amount || 0), 0) || 0
  const pendingInvoices = invoices?.filter(inv => inv.status === 'sent').length || 0

  const stats = [
    {
      name: 'Total Customers',
      value: totalCustomers,
      icon: Users,
      color: 'bg-blue-500',
      change: '+12%',
      changeType: 'increase'
    },
    {
      name: 'Active Subscriptions',
      value: activeSubscriptions,
      icon: Package,
      color: 'bg-green-500',
      change: '+5%',
      changeType: 'increase'
    },
    {
      name: 'Monthly Revenue',
      value: `$${totalRevenue.toLocaleString()}`,
      icon: DollarSign,
      color: 'bg-purple-500',
      change: '+8%',
      changeType: 'increase'
    },
    {
      name: 'Pending Invoices',
      value: pendingInvoices,
      icon: CreditCard,
      color: 'bg-orange-500',
      change: '+3',
      changeType: 'increase'
    }
  ]

  return (
    <div className="space-y-6">
      {/* Welcome header */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h1 className="text-2xl font-bold text-gray-900">
          Welcome back, {user?.full_name}!
        </h1>
        <p className="mt-2 text-gray-600">
          Here's what's happening with your ISP business today.
        </p>
      </div>

      {/* Stats grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat) => {
          const Icon = stat.icon
          return (
            <div key={stat.name} className="card">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-gray-600">{stat.name}</p>
                  <p className="mt-2 text-3xl font-bold text-gray-900">{stat.value}</p>
                  <p className={`mt-2 text-sm ${
                    stat.changeType === 'increase' ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {stat.change} from last month
                  </p>
                </div>
                <div className={`p-3 rounded-lg ${stat.color}`}>
                  <Icon className="w-6 h-6 text-white" />
                </div>
              </div>
            </div>
          )
        })}
      </div>

      {/* Recent activity and quick actions */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Activity */}
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Activity</h3>
          <div className="space-y-4">
            <div className="flex items-center space-x-3">
              <div className="w-2 h-2 bg-green-500 rounded-full"></div>
              <div className="flex-1">
                <p className="text-sm text-gray-900">New customer registered</p>
                <p className="text-xs text-gray-500">2 hours ago</p>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
              <div className="flex-1">
                <p className="text-sm text-gray-900">Invoice generated</p>
                <p className="text-xs text-gray-500">4 hours ago</p>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <div className="w-2 h-2 bg-orange-500 rounded-full"></div>
              <div className="flex-1">
                <p className="text-sm text-gray-900">Payment received</p>
                <p className="text-xs text-gray-500">6 hours ago</p>
              </div>
            </div>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="card">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
          <div className="space-y-3">
            <button className="w-full text-left p-3 rounded-lg border border-gray-200 hover:bg-gray-50 transition-colors">
              <div className="flex items-center space-x-3">
                <Users className="w-5 h-5 text-gray-600" />
                <div>
                  <p className="font-medium text-gray-900">Add New Customer</p>
                  <p className="text-sm text-gray-500">Create a new customer account</p>
                </div>
              </div>
            </button>
            <button className="w-full text-left p-3 rounded-lg border border-gray-200 hover:bg-gray-50 transition-colors">
              <div className="flex items-center space-x-3">
                <Package className="w-5 h-5 text-gray-600" />
                <div>
                  <p className="font-medium text-gray-900">Create Service Package</p>
                  <p className="text-sm text-gray-500">Define a new service offering</p>
                </div>
              </div>
            </button>
            <button className="w-full text-left p-3 rounded-lg border border-gray-200 hover:bg-gray-50 transition-colors">
              <div className="flex items-center space-x-3">
                <Activity className="w-5 h-5 text-gray-600" />
                <div>
                  <p className="font-medium text-gray-900">Generate Invoices</p>
                  <p className="text-sm text-gray-500">Create invoices for all customers</p>
                </div>
              </div>
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Dashboard