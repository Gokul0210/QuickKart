
import { useEffect, useState } from 'react'
import './AdminDashboard.css'

const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:5000/api'

function AdminDashboard({ token, onBack }) {
  const [section, setSection] = useState('overview')
  const [stats, setStats] = useState({})
  const [customers, setCustomers] = useState([])
  const [vendors, setVendors] = useState([])
  const [products, setProducts] = useState([])
  const [orders, setOrders] = useState([])
  const [categories, setCategories] = useState([])
  const [vendorOrders, setVendorOrders] = useState([])
  const [settlements, setSettlements] = useState([])
  const [newCategory, setNewCategory] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const headers = {
    Authorization: `Bearer ${token}`,
    'Content-Type': 'application/json',
  }

  async function apiRequest(path, options = {}) {
    const response = await fetch(`${API}${path}`, {
      ...options,
      headers: { ...headers, ...options.headers },
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || data.error || 'Request failed')
    }

    return data
  }

  async function loadSection(selected = section) {
    setLoading(true)
    setError('')

    try {
      if (selected === 'overview') {
        const data = await apiRequest('/admin/dashboard/stats')
        setStats(data.statistics || {})
      } else if (selected === 'customers') {
        const data = await apiRequest('/admin/customers')
        setCustomers(data.customers || [])
      } else if (selected === 'vendors') {
        const data = await apiRequest('/admin/vendors')
        setVendors(data.vendors || [])
      } else if (selected === 'products') {
        const data = await apiRequest('/admin/products')
        setProducts(data.products || [])
      } else if (selected === 'orders') {
        const data = await apiRequest('/admin/orders')
        setOrders(data.orders || [])
      } else if (selected === 'categories') {
        const data = await apiRequest('/admin/categories')
        setCategories(data.categories || [])
      } else if (selected === 'vendorOrders') {
        const data = await apiRequest('/admin/vendor-orders')
        setVendorOrders(data.vendor_orders || [])
      } else if (selected === 'settlements') {
        const data = await apiRequest('/admin/settlements')
        setSettlements(data.settlements || [])
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadSection('overview')
  }, [])

  function navigate(name) {
    setSection(name)
    loadSection(name)
  }

  async function toggleProduct(product) {
    try {
      const result = await apiRequest(
        `/admin/products/${product.id}/status`,
        {
          method: 'PUT',
          body: JSON.stringify({
            is_active: !product.is_active,
          }),
        }
      )

      await loadSection('products')
      alert(result.message || 'Product status updated')
    } catch (err) {
      setError(err.message)
    }
  }

  async function updateVendorStatus(vendor, status) {
    const action = status === 'approved' ? 'approve' : 'reject'

    if (!window.confirm(`Are you sure you want to ${action} ${vendor.name}?`)) {
      return
    }

    try {
      const result = await apiRequest(
        `/admin/vendors/${vendor.id}/status`,
        {
          method: 'PUT',
          body: JSON.stringify({
            vendor_status: status,
          }),
        }
      )

      await loadSection('vendors')
      alert(result.message || 'Vendor status updated')
    } catch (err) {
      setError(err.message)
    }
  }

  async function addCategory(e) {
    e.preventDefault()

    if (!newCategory.trim()) {
      setError('Please enter a category name.')
      return
    }

    try {
      const result = await apiRequest('/admin/categories', {
        method: 'POST',
        body: JSON.stringify({ name: newCategory.trim() }),
      })

      setNewCategory('')
      await loadSection('categories')
      alert(result.message || 'Category added')
    } catch (err) {
      setError(err.message)
    }
  }

  async function deleteCategory(category) {
    if (!window.confirm(`Delete category "${category.name}"?`)) {
      return
    }

    try {
      const result = await apiRequest(
        `/admin/categories/${category.id}`,
        { method: 'DELETE' }
      )

      await loadSection('categories')
      alert(result.message || 'Category deleted')
    } catch (err) {
      setError(err.message)
    }
  }

  async function settlePayment(settlement) {
    if (
      !window.confirm(
        `Mark settlement #${settlement.id} for ₹${settlement.amount} as settled? This is a demo status update only.`
      )
    ) {
      return
    }

    try {
      const result = await apiRequest(
        `/admin/settlements/${settlement.id}/settle`,
        { method: 'PUT' }
      )

      await loadSection('settlements')
      alert(result.message || 'Settlement updated')
    } catch (err) {
      setError(err.message)
    }
  }

  const menu = [
    { id: 'overview', label: 'Overview', icon: '▦' },
    { id: 'customers', label: 'Customers', icon: '♙' },
    { id: 'vendors', label: 'Vendors', icon: '▣' },
    { id: 'products', label: 'Products', icon: '□' },
    { id: 'orders', label: 'Orders', icon: '▤' },
    { id: 'categories', label: 'Categories', icon: '▧' },
    { id: 'vendorOrders', label: 'Vendor Orders', icon: '▤' },
    { id: 'settlements', label: 'Settlements', icon: '₹' },
  ]

  return (
    <div className="admin-layout">
      <aside className="admin-sidebar">
        <div className="admin-brand">
          <span>🛒</span>
          Quick<span>Kart</span>
          <small>ADMIN PANEL</small>
        </div>

        <div className="admin-menu">
          {menu.map((item) => (
            <button
              key={item.id}
              className={section === item.id ? 'selected' : ''}
              onClick={() => navigate(item.id)}
            >
              <span>{item.icon}</span>
              {item.label}
            </button>
          ))}
        </div>

        <button className="back-button" onClick={onBack}>
          ← Back to Store
        </button>
      </aside>

      <main className="admin-main">
        <header className="admin-topbar">
          <div>
            <h1>{menu.find((item) => item.id === section)?.label}</h1>
            <p>Manage your QuickKart marketplace</p>
          </div>

          <span className="admin-profile">Administrator</span>
        </header>

        {error && (
          <div className="admin-error">
            {error}
            <button onClick={() => setError('')}>×</button>
          </div>
        )}

        {loading ? (
          <div className="admin-loading">Loading data...</div>
        ) : (
          <>
            {section === 'overview' && (
              <div className="stats-grid">
                {[
                  ['Customers', stats.total_customers ?? 0, '♙'],
                  ['Vendors', stats.total_vendors ?? 0, '▣'],
                  ['Products', stats.total_products ?? 0, '□'],
                  ['Orders', stats.total_orders ?? 0, '▤'],
                  ['Active Products', stats.active_products ?? 0, '✓'],
                ].map(([label, value, icon]) => (
                  <div className="stat-card" key={label}>
                    <span>{icon}</span>
                    <p>{label}</p>
                    <h2>{value}</h2>
                  </div>
                ))}
              </div>
            )}

            {section === 'customers' && (
              <div className="admin-table-wrap">
                <h2>Registered Customers</h2>
                <table>
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Name</th>
                      <th>Email</th>
                      <th>Created</th>
                    </tr>
                  </thead>
                  <tbody>
                    {customers.map((c) => (
                      <tr key={c.id}>
                        <td>{c.id}</td>
                        <td>{c.name}</td>
                        <td>{c.email}</td>
                        <td>{c.created_at}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {customers.length === 0 && <p>No customers found.</p>}
              </div>
            )}

            {section === 'vendors' && (
              <div className="admin-table-wrap">
                <h2>Registered Vendors</h2>
                <table>
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Name</th>
                      <th>Email</th>
                      <th>Products</th>
                      <th>Status</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {vendors.map((v) => (
                      <tr key={v.id}>
                        <td>{v.id}</td>
                        <td>{v.name}</td>
                        <td>{v.email}</td>
                        <td>{v.product_count}</td>
                        <td>
                          <span className={`status-${v.vendor_status}`}>
                            {v.vendor_status || 'pending'}
                          </span>
                        </td>
                        <td>
                          {v.vendor_status !== 'approved' && (
                            <button
                              className="status-button"
                              onClick={() => updateVendorStatus(v, 'approved')}
                            >
                              Approve
                            </button>
                          )}
                          {v.vendor_status !== 'rejected' && (
                            <button
                              className="status-button"
                              onClick={() => updateVendorStatus(v, 'rejected')}
                            >
                              Reject
                            </button>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {vendors.length === 0 && <p>No vendors found.</p>}
              </div>
            )}

            {section === 'products' && (
              <div className="admin-table-wrap">
                <h2>Marketplace Products</h2>
                <table>
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Product</th>
                      <th>Category</th>
                      <th>Price</th>
                      <th>Vendor</th>
                      <th>Status</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {products.map((p) => (
                      <tr key={p.id}>
                        <td>{p.id}</td>
                        <td>{p.name}</td>
                        <td>{p.category}</td>
                        <td>₹{Number(p.price).toFixed(2)}</td>
                        <td>{p.vendor_name || '—'}</td>
                        <td>
                          <span className={p.is_active ? 'status-active' : 'status-inactive'}>
                            {p.is_active ? 'Active' : 'Inactive'}
                          </span>
                        </td>
                        <td>
                          <button
                            className="status-button"
                            onClick={() => toggleProduct(p)}
                          >
                            {p.is_active ? 'Deactivate' : 'Activate'}
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {products.length === 0 && <p>No products found.</p>}
              </div>
            )}

            {section === 'orders' && (
              <div className="admin-table-wrap">
                <h2>Customer Orders</h2>
                <table>
                  <thead>
                    <tr>
                      <th>Order ID</th>
                      <th>Customer</th>
                      <th>Total</th>
                      <th>Status</th>
                      <th>Created</th>
                    </tr>
                  </thead>
                  <tbody>
                    {orders.map((o) => (
                      <tr key={o.order_id}>
                        <td>#{o.order_id}</td>
                        <td>{o.customer_name || o.customer_id}</td>
                        <td>₹{Number(o.total_amount).toFixed(2)}</td>
                        <td>{o.status}</td>
                        <td>{o.created_at}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {orders.length === 0 && <p>No orders found.</p>}
              </div>
            )}

            {/* CATEGORIES */}
            {section === 'categories' && (
              <div className="admin-table-wrap">
                <h2>Manage Categories</h2>

                <form onSubmit={addCategory} className="category-form">
                  <input
                    type="text"
                    value={newCategory}
                    onChange={(e) => setNewCategory(e.target.value)}
                    placeholder="Enter category name"
                    required
                  />
                  <button type="submit" className="status-button">
                    Add Category
                  </button>
                </form>

                <table>
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Category Name</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {categories.map((c) => (
                      <tr key={c.id}>
                        <td>{c.id}</td>
                        <td>{c.name}</td>
                        <td>
                          <button
                            className="status-button"
                            onClick={() => deleteCategory(c)}
                          >
                            Delete
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {categories.length === 0 && <p>No categories added yet.</p>}
              </div>
            )}

            {/* VENDOR ORDERS */}
            {section === 'vendorOrders' && (
              <div className="admin-table-wrap">
                <h2>Vendor-wise Orders</h2>
                <table>
                  <thead>
                    <tr>
                      <th>Vendor Order</th>
                      <th>Customer Order</th>
                      <th>Vendor</th>
                      <th>Products</th>
                      <th>Order Total</th>
                      <th>Commission (10%)</th>
                      <th>Vendor Payable</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {vendorOrders.map((v) => (
                      <tr key={v.vendor_order_id}>
                        <td>#{v.vendor_order_id}</td>
                        <td>#{v.order_id}</td>
                        <td>{v.vendor_name}</td>
                        <td>
                          {v.items?.map((item, index) => (
                            <div key={index}>
                              {item.product_name} × {item.quantity}
                              <small> ({item.status})</small>
                            </div>
                          ))}
                        </td>
                        <td>₹{Number(v.total_amount).toFixed(2)}</td>
                        <td>₹{Number(v.commission_amount).toFixed(2)}</td>
                        <td>₹{Number(v.vendor_amount).toFixed(2)}</td>
                        <td>{v.status}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {vendorOrders.length === 0 && <p>No vendor orders found.</p>}
              </div>
            )}

            {/* SETTLEMENTS */}
            {section === 'settlements' && (
              <div className="admin-table-wrap">
                <h2>Vendor Settlements</h2>
                <p>Demo settlement records. No actual money is transferred.</p>

                <table>
                  <thead>
                    <tr>
                      <th>Settlement ID</th>
                      <th>Order ID</th>
                      <th>Vendor</th>
                      <th>Payable Amount</th>
                      <th>Method</th>
                      <th>Status</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {settlements.map((s) => (
                      <tr key={s.id}>
                        <td>#{s.id}</td>
                        <td>#{s.order_id}</td>
                        <td>{s.vendor_name}</td>
                        <td>₹{Number(s.amount).toFixed(2)}</td>
                        <td>{s.payment_method}</td>
                        <td>{s.status}</td>
                        <td>
                          {s.status === 'pending' ? (
                            <button
                              className="status-button"
                              onClick={() => settlePayment(s)}
                            >
                              Mark Settled
                            </button>
                          ) : (
                            '—'
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {settlements.length === 0 && <p>No settlements found.</p>}
              </div>
            )}
          </>
        )}
      </main>
    </div>
  )
}

export default AdminDashboard

