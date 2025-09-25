import { Plus } from 'lucide-react'
import { Link } from 'react-router-dom'

const ServicePackages = () => {
  const packages = [
    {
      id: 1,
      name: 'Basic Plan',
      download_speed: '10 Mbps',
      upload_speed: '5 Mbps',
      price: 29.99,
      status: 'active'
    },
    {
      id: 2,
      name: 'Standard Plan',
      download_speed: '25 Mbps',
      upload_speed: '10 Mbps',
      price: 49.99,
      status: 'active'
    },
    {
      id: 3,
      name: 'Premium Plan',
      download_speed: '50 Mbps',
      upload_speed: '25 Mbps',
      price: 79.99,
      status: 'active'
    }
  ]

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Service Packages</h1>
        <Link to="/service-packages/new" className="btn-primary flex items-center space-x-2">
          <Plus className="w-4 h-4" />
          <span>Add Package</span>
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {packages.map((pkg) => (
          <div key={pkg.id} className="card">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900">{pkg.name}</h3>
              <span className={`px-2 py-1 text-xs font-semibold rounded-full ${
                pkg.status === 'active' ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
              }`}>
                {pkg.status}
              </span>
            </div>
            
            <div className="space-y-2 mb-4">
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Download:</span>
                <span className="text-sm font-medium">{pkg.download_speed}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Upload:</span>
                <span className="text-sm font-medium">{pkg.upload_speed}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Price:</span>
                <span className="text-sm font-medium">${pkg.price}/month</span>
              </div>
            </div>
            
            <button className="w-full btn-secondary">
              Edit Package
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}

export default ServicePackages