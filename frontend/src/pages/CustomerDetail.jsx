import { useParams } from 'react-router-dom'
import { useQuery } from 'react-query'
import { customerService } from '../services/customers'

const CustomerDetail = () => {
  const { id } = useParams()
  
  const { data: customer, isLoading, error } = useQuery(
    ['customer', id],
    () => customerService.getCustomer(id)
  )

  if (isLoading) {
    return <div>Loading...</div>
  }

  if (error) {
    return <div>Error: {error.message}</div>
  }

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900">Customer Detail</h1>
      <div className="mt-6">
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">{customer?.name}</h2>
          <div className="space-y-3">
            <div>
              <span className="font-medium">Email:</span> {customer?.email}
            </div>
            <div>
              <span className="font-medium">Phone:</span> {customer?.phone}
            </div>
            <div>
              <span className="font-medium">Status:</span> {customer?.status}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default CustomerDetail