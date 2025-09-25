import { useState } from 'react'
import { Wifi, WifiOff, Settings, Activity } from 'lucide-react'

const RouterDevices = () => {
  const [selectedDevice, setSelectedDevice] = useState(null)

  const devices = [
    {
      id: 1,
      name: 'MikroTik Router 1',
      host: '192.168.1.1',
      type: 'mikrotik',
      status: 'online',
      last_seen: '2024-01-20 10:30:00',
      active_connections: 45
    },
    {
      id: 2,
      name: 'MikroTik Router 2',
      host: '192.168.1.2',
      type: 'mikrotik',
      status: 'offline',
      last_seen: '2024-01-19 15:45:00',
      active_connections: 0
    }
  ]

  const getStatusColor = (status) => {
    return status === 'online' ? 'text-green-600' : 'text-red-600'
  }

  const getStatusIcon = (status) => {
    return status === 'online' ? Wifi : WifiOff
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Router Devices</h1>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {devices.map((device) => {
          const StatusIcon = getStatusIcon(device.status)
          return (
            <div key={device.id} className="card">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900">{device.name}</h3>
                  <p className="text-sm text-gray-500">{device.host}</p>
                </div>
                <div className={`flex items-center space-x-1 ${getStatusColor(device.status)}`}>
                  <StatusIcon className="w-5 h-5" />
                  <span className="text-sm font-medium capitalize">{device.status}</span>
                </div>
              </div>

              <div className="space-y-3 mb-6">
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Type:</span>
                  <span className="text-sm font-medium capitalize">{device.type}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Active Connections:</span>
                  <span className="text-sm font-medium">{device.active_connections}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Last Seen:</span>
                  <span className="text-sm font-medium">{device.last_seen}</span>
                </div>
              </div>

              <div className="flex items-center space-x-3">
                <button className="btn-secondary flex items-center space-x-2">
                  <Activity className="w-4 h-4" />
                  <span>Status</span>
                </button>
                <button className="btn-secondary flex items-center space-x-2">
                  <Settings className="w-4 h-4" />
                  <span>Configure</span>
                </button>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}

export default RouterDevices