
import { useEffect, useState } from 'react'
import './VendorDashboard.css'

const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:5000/api'

function VendorDashboard({ onBack }) {
  const [token, setToken] = useState('')
  const [vendor, setVendor] = useState(null)

  // Login state
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  // Registration state
  const [showRegister, setShowRegister] = useState(false)
  const [registerName, setRegisterName] = useState('')
  const [registerEmail, setRegisterEmail] = useState('')
  const [registerPassword, setRegisterPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')

  const [authError, setAuthError] = useState('')
  const [loading, setLoading] = useState(false)

  // Dashboard state
  const [section, setSection] = useState('overview')
  const [products, setProducts] = useState([])
  const [orders, setOrders] = useState([])
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  const emptyForm = {
    name: '',
    description: '',
    category: '',
    quantity: '',
    price: '',
    stock: '',
    image_url: '',
  }

  const [form, setForm] = useState(emptyForm)
  const [editingId, setEditingId] = useState(null)

  const [selectedImage, setSelectedImage] = useState(null)
  const [imagePreview, setImagePreview] = useState('')
  const [uploadingImage, setUploadingImage] = useState(false)

  // API REQUEST
  async function apiRequest(path, options = {}) {
    const response = await fetch(`${API}${path}`, {
      ...options,
      headers: {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json',
        ...options.headers,
      },
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.message || 'Request failed')
    }

    return data
  }

  // VENDOR LOGIN
  async function handleLogin(e) {
    e.preventDefault()
    setAuthError('')
    setLoading(true)

    try {
      const response = await fetch(`${API}/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email,
          password,
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.message || 'Login failed')
      }

      if (data.user?.role !== 'vendor') {
        throw new Error('Vendor account required.')
      }

      setToken(data.access_token)
      setVendor(data.user)
      setPassword('')
    } catch (err) {
      setAuthError(err.message)
    } finally {
      setLoading(false)
    }
  }

  // VENDOR REGISTRATION
  async function handleRegister(e) {
    e.preventDefault()
    setAuthError('')

    if (registerPassword.length < 8) {
      setAuthError('Password must contain at least 8 characters.')
      return
    }

    if (registerPassword !== confirmPassword) {
      setAuthError('Passwords do not match.')
      return
    }

    setLoading(true)

    try {
      const response = await fetch(`${API}/auth/register`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          name: registerName.trim(),
          email: registerEmail.trim(),
          password: registerPassword,
          role: 'vendor',
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.message || 'Registration failed')
      }

      setRegisterName('')
      setRegisterEmail('')
      setRegisterPassword('')
      setConfirmPassword('')
      setShowRegister(false)

      alert(
        data.message ||
        'Registration submitted. Please wait for admin approval.'
      )
    } catch (err) {
      setAuthError(err.message)
    } finally {
      setLoading(false)
    }
  }

  // LOAD PRODUCTS
  async function loadProducts() {
    const data = await apiRequest('/vendor/products')
    setProducts(data.products || [])
  }

  // LOAD ORDERS
  async function loadOrders() {
    const data = await apiRequest('/vendor/orders')
    setOrders(data.orders || [])
  }

  // LOAD DASHBOARD
  async function loadDashboard() {
    setError('')

    try {
      await Promise.all([
        loadProducts(),
        loadOrders(),
      ])
    } catch (err) {
      setError(err.message)
    }
  }

  useEffect(() => {
    if (token) {
      loadDashboard()
    }
  }, [token])

  // NAVIGATION
  async function navigate(name) {
    setSection(name)
    setMessage('')
    setError('')

    try {
      if (name === 'overview' || name === 'products') {
        await loadProducts()
      }

      if (name === 'overview' || name === 'orders') {
        await loadOrders()
      }
    } catch (err) {
      setError(err.message)
    }
  }

  // PRODUCT FORM
  function handleFormChange(e) {
    const { name, value } = e.target

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }))
  }

  // SELECT PRODUCT IMAGE
  function handleImageChange(e) {
    const file = e.target.files?.[0]

    if (!file) return

    const allowedTypes = ['image/jpeg', 'image/png', 'image/webp']

    if (!allowedTypes.includes(file.type)) {
      setError('Please select a JPG, PNG, or WEBP image.')
      e.target.value = ''
      return
    }

    if (file.size > 5 * 1024 * 1024) {
      setError('Image size must be 5 MB or less.')
      e.target.value = ''
      return
    }

    setImagePreview((previousPreview) => {
      if (previousPreview.startsWith('blob:')) {
        URL.revokeObjectURL(previousPreview)
      }
      return URL.createObjectURL(file)
    })
    setSelectedImage(file)
    setError('')
  }

  // UPLOAD IMAGE TO CLOUDINARY
  async function uploadImage() {
    if (!selectedImage) {
      return form.image_url
    }

    setUploadingImage(true)

    try {
      const imageData = new FormData()

      imageData.append('file', selectedImage)
      imageData.append('upload_preset', 'quickkart_products')

      const response = await fetch(
        'https://api.cloudinary.com/v1_1/m31pm5or/image/upload',
        {
          method: 'POST',
          body: imageData,
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error?.message || 'Image upload failed.')
      }

      return data.secure_url
    } finally {
      setUploadingImage(false)
    }
  }
  // ADD OR UPDATE PRODUCT
  
  async function saveProduct(e) {
    e.preventDefault()
    setError('')
    setMessage('')

    try {
      const imageUrl = await uploadImage()

      const body = {
        ...form,
        image_url: imageUrl,
        price: Number(form.price),
        stock: Number(form.stock),
      }

      const path = editingId
        ? `/vendor/products/${editingId}`
        : '/vendor/products'

      const data = await apiRequest(path, {
        method: editingId ? 'PUT' : 'POST',
        body: JSON.stringify(body),
      })

      setMessage(data.message || 'Product saved successfully.')
      setForm(emptyForm)
      setEditingId(null)
      setSelectedImage(null)
      setImagePreview((previousPreview) => {
        if (previousPreview.startsWith('blob:')) {
          URL.revokeObjectURL(previousPreview)
        }
        return ''
      })
      const fileInput = document.getElementById('vendor-product-image')
      if (fileInput) fileInput.value = ''

      await loadProducts()
    } catch (err) {
      setError(err.message)
    }
  }


  // EDIT PRODUCT
  function editProduct(product) {
    setEditingId(product.id)

    setForm({
      name: product.name || '',
      description: product.description || '',
      category: product.category || '',
      quantity: product.quantity || '',
      price: String(product.price ?? ''),
      stock: String(product.stock ?? ''),
      image_url: product.image_url || '',
    })
    setSelectedImage(null)
    setImagePreview(product.image_url || '')

    setSection('products')
    setMessage('')
    setError('')

    window.scrollTo({
      top: 0,
      behavior: 'smooth',
    })
  }

  // DELETE PRODUCT
  async function deleteProduct(productId) {
    const confirmed = window.confirm(
      'Are you sure you want to delete this product?'
    )

    if (!confirmed) return

    try {
      const data = await apiRequest(
        `/vendor/products/${productId}`,
        {
          method: 'DELETE',
        }
      )

      setMessage(data.message || 'Product deleted successfully.')
      await loadProducts()
    } catch (err) {
      setError(err.message)
    }
  }

  // UPDATE ORDER STATUS
  async function updateOrderStatus(orderId, status) {
    try {
      const data = await apiRequest(
        `/vendor/orders/${orderId}/status`,
        {
          method: 'PUT',
          body: JSON.stringify({ status }),
        }
      )

      setMessage(data.message || 'Order status updated.')
      await loadOrders()
    } catch (err) {
      setError(err.message)
    }
  }

  // LOGOUT
  function logout() {
    setToken('')
    setVendor(null)
    setProducts([])
    setOrders([])
    setSection('overview')
    setMessage('')
    setError('')
    setEmail('')
    setPassword('')
    setAuthError('')
  }

  // LOGIN AND REGISTRATION SCREEN
  if (!token) {
    return (
      <div className="vendor-auth-page">
        <div className="vendor-auth-card">

          <button
            className="vendor-back"
            onClick={onBack}
          >
            ← Back to QuickKart
          </button>

          <div className="vendor-logo">
            🛒 Quick<span>Kart</span>
          </div>

          <h1>
            {showRegister
              ? 'Vendor Registration'
              : 'Vendor Login'}
          </h1>

          <p>
            {showRegister
              ? 'Create your vendor account and start selling on QuickKart.'
              : 'Manage your products and customer orders.'}
          </p>

          {authError && (
            <div className="vendor-error">
              {authError}
            </div>
          )}

          {showRegister ? (
            <form onSubmit={handleRegister}>

              <label>Vendor Name</label>
              <input
                type="text"
                value={registerName}
                onChange={(e) =>
                  setRegisterName(e.target.value)
                }
                placeholder="Enter vendor name"
                required
              />

              <label>Email Address</label>
              <input
                type="email"
                value={registerEmail}
                onChange={(e) =>
                  setRegisterEmail(e.target.value)
                }
                placeholder="Enter email address"
                required
              />

              <label>Password</label>
              <input
                type="password"
                value={registerPassword}
                onChange={(e) =>
                  setRegisterPassword(e.target.value)
                }
                placeholder="Minimum 8 characters"
                minLength={8}
                required
              />

              <label>Confirm Password</label>
              <input
                type="password"
                value={confirmPassword}
                onChange={(e) =>
                  setConfirmPassword(e.target.value)
                }
                placeholder="Confirm your password"
                required
              />

              <button
                type="submit"
                disabled={loading}
              >
                {loading
                  ? 'Registering...'
                  : 'Create Vendor Account'}
              </button>

              <p className="vendor-auth-switch">
                Already have an account?{' '}
                <button
                  type="button"
                  onClick={() => {
                    setShowRegister(false)
                    setAuthError('')
                  }}
                >
                  Login
                </button>
              </p>

            </form>
          ) : (
            <form onSubmit={handleLogin}>

              <label>Email Address</label>
              <input
                type="email"
                value={email}
                onChange={(e) =>
                  setEmail(e.target.value)
                }
                placeholder="Enter vendor email"
                required
              />

              <label>Password</label>
              <input
                type="password"
                value={password}
                onChange={(e) =>
                  setPassword(e.target.value)
                }
                placeholder="Enter password"
                required
              />

              <button
                type="submit"
                disabled={loading}
              >
                {loading
                  ? 'Signing in...'
                  : 'Vendor Login'}
              </button>

              <p className="vendor-auth-switch">
                Don't have a vendor account?{' '}
                <button
                  type="button"
                  onClick={() => {
                    setShowRegister(true)
                    setAuthError('')
                  }}
                >
                  Register Now
                </button>
              </p>

            </form>
          )}
        </div>
      </div>
    )
  }

  // DASHBOARD STATISTICS
  const totalOrders = orders.length

  const pendingOrders = orders.filter(
    (order) => order.order_status === 'pending'
  ).length

  return (
    <div className="vendor-layout">

      <aside className="vendor-sidebar">

        <div className="vendor-logo">
          🛒 Quick<span>Kart</span>
        </div>

        <p className="vendor-welcome">
          Welcome, {vendor?.name}
        </p>

        <nav>
          <button
            className={section === 'overview' ? 'active' : ''}
            onClick={() => navigate('overview')}
          >
            📊 Overview
          </button>

          <button
            className={section === 'products' ? 'active' : ''}
            onClick={() => navigate('products')}
          >
            📦 My Products
          </button>

          <button
            className={section === 'orders' ? 'active' : ''}
            onClick={() => navigate('orders')}
          >
            🛒 My Orders
          </button>
        </nav>

        <button
          className="vendor-logout"
          onClick={logout}
        >
          Logout
        </button>

      </aside>

      <main className="vendor-main">

        <header className="vendor-header">
          <div>
            <h1>
              {section === 'overview'
                ? 'Vendor Overview'
                : section === 'products'
                  ? 'Product Management'
                  : 'Order Management'}
            </h1>

            <p>Manage your QuickKart vendor account.</p>
          </div>

          <span>{vendor?.name}</span>
        </header>

        {message && (
          <div className="vendor-success">
            {message}
          </div>
        )}

        {error && (
          <div className="vendor-error">
            {error}
          </div>
        )}

        {/* OVERVIEW */}
        {section === 'overview' && (
          <>
            <div className="vendor-stats">

              <article>
                <span>Total Products</span>
                <strong>{products.length}</strong>
              </article>

              <article>
                <span>Total Orders</span>
                <strong>{totalOrders}</strong>
              </article>

              <article>
                <span>Pending Orders</span>
                <strong>{pendingOrders}</strong>
              </article>

            </div>

            <div className="vendor-panel">
              <h2>Recent Orders</h2>

              {orders.length === 0 ? (
                <p>No orders received yet.</p>
              ) : (
                orders.slice(0, 5).map((order) => (
                  <div
                    className="vendor-order-row"
                    key={order.order_id}
                  >
                    <div>
                      <strong>
                        Order #{order.order_id}
                      </strong>

                      <p>
                        {order.product_name} × {order.quantity}
                      </p>
                    </div>

                    <span className="vendor-status">
                      {order.order_status}
                    </span>
                  </div>
                ))
              )}
            </div>
          </>
        )}

        {/* PRODUCT MANAGEMENT */}
        {section === 'products' && (
          <>
            <div className="vendor-panel">

              <h2>
                {editingId
                  ? 'Edit Product'
                  : 'Add New Product'}
              </h2>

              <form
                className="vendor-product-form"
                onSubmit={saveProduct}
              >

                <label>Product Name</label>
                <input
                  name="name"
                  value={form.name}
                  onChange={handleFormChange}
                  required
                />

                <label>Description</label>
                <textarea
                  name="description"
                  value={form.description}
                  onChange={handleFormChange}
                  required
                />

                <label>Category</label>
                <input
                  name="category"
                  value={form.category}
                  onChange={handleFormChange}
                  placeholder="Example: Groceries"
                  required
                />

                <label>Quantity / Unit</label>
                <input
                  name="quantity"
                  value={form.quantity}
                  onChange={handleFormChange}
                  placeholder="Example: 1 kg"
                  required
                />

                <label>Price (₹)</label>
                <input
                  name="price"
                  type="number"
                  min="0.01"
                  step="0.01"
                  value={form.price}
                  onChange={handleFormChange}
                  required
                />

                <label>Stock</label>
                <input
                  name="stock"
                  type="number"
                  min="0"
                  step="1"
                  value={form.stock}
                  onChange={handleFormChange}
                  required
                />

                <label>Upload Product Image</label>

                <input
                  id="vendor-product-image"
                  type="file"
                  accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
                  onChange={handleImageChange}
                />
                <small>JPG, PNG, or WEBP. Maximum size: 5 MB.</small>

                {imagePreview && (
                  <div className="vendor-image-preview">
                    <img
                      src={imagePreview}
                      alt="Product preview"
                      style={{
                        width: '150px',
                        height: '150px',
                        objectFit: 'contain',
                      }}
                    />
                  </div>
                )}

                <div className="vendor-form-actions">

                  <button type="submit" disabled={uploadingImage}>
                    {uploadingImage
                      ? 'Uploading Image...'
                      : editingId
                        ? 'Update Product'
                        : 'Add Product'}
                  </button>

                  {editingId && (
                    <button
                      type="button"
                      className="vendor-cancel"
                      onClick={() => {
                        setEditingId(null)
                        setForm(emptyForm)
                        setSelectedImage(null)
                        setImagePreview((previousPreview) => {
                          if (previousPreview.startsWith('blob:')) {
                            URL.revokeObjectURL(previousPreview)
                          }
                          return ''
                        })
                        const fileInput = document.getElementById('vendor-product-image')
                        if (fileInput) fileInput.value = ''
                      }}
                    >
                      Cancel
                    </button>
                  )}

                </div>
              </form>
            </div>

            <div className="vendor-panel">

              <h2>
                My Products ({products.length})
              </h2>

              {products.length === 0 ? (
                <p>No products added yet.</p>
              ) : (
                <div className="vendor-table-wrap">

                  <table className="vendor-table">

                    <thead>
                      <tr>
                        <th>Product</th>
                        <th>Price</th>
                        <th>Stock</th>
                        <th>Actions</th>
                      </tr>
                    </thead>

                    <tbody>
                      {products.map((product) => (
                        <tr key={product.id}>

                          <td>{product.name}</td>
                          <td>₹{product.price}</td>
                          <td>{product.stock}</td>

                          <td>
                            <button
                              className="vendor-edit"
                              onClick={() =>
                                editProduct(product)
                              }
                            >
                              Edit
                            </button>

                            <button
                              className="vendor-delete"
                              onClick={() =>
                                deleteProduct(product.id)
                              }
                            >
                              Delete
                            </button>
                          </td>

                        </tr>
                      ))}
                    </tbody>

                  </table>
                </div>
              )}
            </div>
          </>
        )}

        {/* ORDER MANAGEMENT */}
        {section === 'orders' && (
          <div className="vendor-panel">

            <h2>
              Customer Orders ({orders.length})
            </h2>

            {orders.length === 0 ? (
              <p>No customer orders yet.</p>
            ) : (
              orders.map((order, index) => (
                <article
                  className="vendor-order-card"
                  key={`${order.order_id}-${order.product_id}-${index}`}
                >

                  <div className="vendor-order-heading">
                    <h3>
                      Order #{order.order_id}
                    </h3>

                    <span className="vendor-status">
                      {order.order_status}
                    </span>
                  </div>

                  <p>
                    <strong>Product:</strong> {order.product_name}
                  </p>

                  <p>
                    <strong>Quantity:</strong> {order.quantity}
                  </p>

                  <p>
                    <strong>Customer ID:</strong> {order.customer_id}
                  </p>

                  <p>
                    <strong>Delivery Address:</strong> {order.shipping_address}
                  </p>

                  <p>
                    <strong>Order Date:</strong>{' '}
                    {order.created_at
                      ? new Date(order.created_at).toLocaleString()
                      : 'N/A'}
                  </p>

                  
                  <div className="vendor-order-actions">

                    {order.order_status === 'pending' && (
                      <button
                        onClick={() =>
                          updateOrderStatus(order.order_id, 'confirmed')
                        }
                      >
                        Confirm Order
                      </button>
                    )}

                    {order.order_status === 'confirmed' && (
                      <button
                        onClick={() =>
                          updateOrderStatus(order.order_id, 'shipped')
                        }
                      >
                        Mark as Shipped
                      </button>
                    )}

                    {order.order_status === 'shipped' && (
                      <button
                        onClick={() =>
                          updateOrderStatus(order.order_id, 'delivered')
                        }
                      >
                        Mark as Delivered
                      </button>
                    )}

                    {['pending', 'confirmed', 'processing'].includes(
                      order.order_status
                    ) && (
                      <button
                        className="vendor-delete"
                        onClick={() => {
                          const confirmed = window.confirm(
                            `Are you sure you want to cancel Order #${order.order_id} for ${order.product_name}?`
                          )

                          if (confirmed) {
                            updateOrderStatus(order.order_id, 'cancelled')
                          }
                        }}
                      >
                        Cancel Order
                      </button>
                    )}

                  </div>

                </article>
              ))
            )}
          </div>
        )}

      </main>
    </div>
  )
}

export default VendorDashboard

