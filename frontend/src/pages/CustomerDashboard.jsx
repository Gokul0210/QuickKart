
import { useEffect, useState } from 'react'
import './CustomerDashboard.css'

const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:5000/api'

function CustomerDashboard({ onBack }) {
  const [token, setToken] = useState('')
  const [user, setUser] = useState(null)
  const [authMode, setAuthMode] = useState('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [name, setName] = useState('')
  const [authError, setAuthError] = useState('')
  const [loading, setLoading] = useState(false)

  const [section, setSection] = useState('marketplace')
  const [products, setProducts] = useState([])
  const [cart, setCart] = useState([])
  const [total, setTotal] = useState(0)
  const [orders, setOrders] = useState([])
  const [search, setSearch] = useState('')
  const [address, setAddress] = useState('')
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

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

  // CUSTOMER LOGIN AND REGISTRATION
  async function handleAuth(e) {
    e.preventDefault()
    setAuthError('')
    setLoading(true)

    try {
      const endpoint = authMode === 'login'
        ? '/auth/login'
        : '/auth/register'

      const body = authMode === 'login'
        ? { email, password }
        : { name: name.trim(), email: email.trim(), password, role: 'customer' }

      const response = await fetch(`${API}${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.message || 'Authentication failed')
      }

      if (authMode === 'register') {
        setMessage('Registration successful. Please log in.')
        setAuthMode('login')
        setPassword('')
        return
      }

      if (data.user?.role !== 'customer') {
        throw new Error('Customer account required.')
      }

      setToken(data.access_token)
      setUser(data.user)
      setPassword('')
    } catch (err) {
      setAuthError(err.message)
    } finally {
      setLoading(false)
    }
  }

  // LOAD PRODUCTS
  async function loadProducts() {
    const data = await apiRequest('/marketplace/products')
    setProducts(data.products || [])
  }

  // LOAD CART
  async function loadCart() {
    const data = await apiRequest('/customer/cart')
    setCart(data.items || [])
    setTotal(Number(data.total_amount || 0))
  }

  // LOAD ORDERS
  async function loadOrders() {
    const data = await apiRequest('/customer/orders')
    setOrders(data.orders || [])
  }

  // NAVIGATION
  async function navigate(name) {
    setSection(name)
    setMessage('')
    setError('')

    try {
      if (name === 'marketplace') await loadProducts()
      if (name === 'cart') await loadCart()
      if (name === 'orders') await loadOrders()
    } catch (err) {
      setError(err.message)
    }
  }

  useEffect(() => {
    if (token) {
      loadProducts().catch((err) => setError(err.message))
    }
  }, [token])

  // ADD TO CART
  async function addToCart(productId) {
    setError('')
    setMessage('')

    try {
      const data = await apiRequest('/customer/cart', {
        method: 'POST',
        body: JSON.stringify({
          product_id: productId,
          quantity: 1,
        }),
      })

      setMessage(data.message || 'Product added to cart.')

      if (section === 'cart') {
        await loadCart()
      }
    } catch (err) {
      setError(err.message)
    }
  }

  // UPDATE CART QUANTITY
  async function updateQuantity(item, quantity) {
    if (quantity < 1) return

    try {
      await apiRequest(`/customer/cart/${item.cart_item_id}`, {
        method: 'PUT',
        body: JSON.stringify({ quantity }),
      })

      await loadCart()
    } catch (err) {
      setError(err.message)
    }
  }

  // REMOVE CART ITEM
  async function removeItem(itemId) {
    try {
      const data = await apiRequest(`/customer/cart/${itemId}`, {
        method: 'DELETE',
      })

      setMessage(data.message || 'Product removed.')
      await loadCart()
    } catch (err) {
      setError(err.message)
    }
  }

  // CHECKOUT
  async function checkout(e) {
    e.preventDefault()
    setError('')
    setMessage('')

    try {
      const data = await apiRequest('/customer/checkout', {
        method: 'POST',
        body: JSON.stringify({
          shipping_address: address.trim(),
        }),
      })

      setMessage(
        `Order #${data.order_id} placed successfully. Total: ₹${data.total_amount}`
      )

      setAddress('')
      await loadCart()
      await loadOrders()
      setSection('orders')
    } catch (err) {
      setError(err.message)
    }
  }

  // LOGOUT
  function logout() {
    setToken('')
    setUser(null)
    setProducts([])
    setCart([])
    setOrders([])
    setSection('marketplace')
    setPassword('')
    setMessage('')
    setError('')
    setSearch('')
    setAddress('')
  }

  // LOGIN SCREEN
  if (!token) {
    return (
      <div className="customer-auth-page">
        <div className="customer-auth-card">

          <button className="customer-back" onClick={onBack}>
            ← Back to QuickKart
          </button>

          <div className="customer-logo">
            🛒 Quick<span>Kart</span>
          </div>

          <h1>
            {authMode === 'login'
              ? 'Customer Login'
              : 'Create Account'}
          </h1>

          <p>Access your QuickKart marketplace account.</p>

          {message && (
            <div className="customer-success">{message}</div>
          )}

          {authError && (
            <div className="customer-error">{authError}</div>
          )}

          <form onSubmit={handleAuth}>
            {authMode === 'register' && (
              <>
                <label>Full Name</label>
                <input
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="Enter your name"
                  required
                />
              </>
            )}

            <label>Email Address</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Enter your email"
              required
            />

            <label>Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Minimum 8 characters"
              minLength={8}
              required
            />

            <button type="submit" disabled={loading}>
              {loading
                ? 'Please wait...'
                : authMode === 'login'
                  ? 'Login'
                  : 'Register'}
            </button>
          </form>

          <p className="customer-switch">
            {authMode === 'login'
              ? "Don't have an account?"
              : 'Already have an account?'}

            <button
              type="button"
              onClick={() => {
                setAuthMode(authMode === 'login' ? 'register' : 'login')
                setAuthError('')
                setMessage('')
              }}
            >
              {authMode === 'login' ? ' Register' : ' Login'}
            </button>
          </p>
        </div>
      </div>
    )
  }

  // MARKETPLACE SEARCH
  const visibleProducts = products.filter((product) =>
    (product.name || '').toLowerCase().includes(search.toLowerCase()) ||
    (product.category || '').toLowerCase().includes(search.toLowerCase())
  )

  return (
    <div className="customer-layout">

      {/* SIDEBAR */}
      <aside className="customer-sidebar">

        <div className="customer-logo">
          🛒 Quick<span>Kart</span>
        </div>

        <p className="customer-welcome">
          Welcome, {user?.name}
        </p>

        <nav>
          <button
            className={section === 'marketplace' ? 'active' : ''}
            onClick={() => navigate('marketplace')}
          >
            🛍️ Marketplace
          </button>

          <button
            className={section === 'cart' ? 'active' : ''}
            onClick={() => navigate('cart')}
          >
            🛒 My Cart
          </button>

          <button
            className={section === 'orders' ? 'active' : ''}
            onClick={() => navigate('orders')}
          >
            📦 My Orders
          </button>
        </nav>

        <button className="customer-logout" onClick={logout}>
          Logout
        </button>

      </aside>

      {/* MAIN CONTENT */}
      <main className="customer-main">

        <header className="customer-header">
          <div>
            <h1>
              {section === 'marketplace'
                ? 'Marketplace'
                : section === 'cart'
                  ? 'My Shopping Cart'
                  : 'My Orders'}
            </h1>

            <p>Shop your favourite products on QuickKart.</p>
          </div>

          <span className="customer-user">
            {user?.name}
          </span>
        </header>

        {message && (
          <div className="customer-success">{message}</div>
        )}

        {error && (
          <div className="customer-error">{error}</div>
        )}

        {/* MARKETPLACE */}
        {section === 'marketplace' && (
          <>
            <div className="customer-search">
              <input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search products or categories..."
              />

              <button onClick={() => setSearch('')}>
                Clear
              </button>
            </div>

            <div className="customer-product-grid">
              {visibleProducts.map((product) => (
                <article
                  className="customer-product-card"
                  key={product.id}
                >
                  {product.image_url ? (
                    <img
                      src={product.image_url}
                      alt={product.name}
                    />
                  ) : (
                    <div className="customer-product-placeholder">
                      🛍️
                    </div>
                  )}

                  <div className="customer-product-info">
                    <span>{product.category}</span>
                    <h3>{product.name}</h3>
                    <p>{product.description}</p>

                    <strong>₹{product.price}</strong>

                    <small>
                      Quantity: {product.quantity}
                    </small>

                    <small>
                      Stock: {product.stock}
                    </small>

                    <small>
                      Vendor: {product.vendor_name}
                    </small>

                    <button
                      disabled={Number(product.stock) <= 0}
                      onClick={() => addToCart(product.id)}
                    >
                      {Number(product.stock) > 0
                        ? 'Add to Cart'
                        : 'Out of Stock'}
                    </button>
                  </div>
                </article>
              ))}
            </div>

            {visibleProducts.length === 0 && (
              <p className="customer-empty">
                No products found.
              </p>
            )}
          </>
        )}

        {/* SHOPPING CART */}
        {section === 'cart' && (
          <div className="customer-panel">

            {cart.length === 0 ? (
              <p>Your shopping cart is empty.</p>
            ) : (
              <>
                {cart.map((item) => (
                  <div
                    className="customer-cart-item"
                    key={item.cart_item_id}
                  >
                    <div>
                      <h3>{item.name}</h3>
                      <p>₹{item.unit_price} per item</p>
                      <p>Subtotal: ₹{item.subtotal}</p>
                      <small>Available stock: {item.stock}</small>
                    </div>

                    <div className="customer-cart-actions">

                      <button
                        disabled={item.quantity <= 1}
                        onClick={() =>
                          updateQuantity(item, item.quantity - 1)
                        }
                      >
                        −
                      </button>

                      <strong>{item.quantity}</strong>

                      <button
                        disabled={item.quantity >= item.stock}
                        onClick={() =>
                          updateQuantity(item, item.quantity + 1)
                        }
                      >
                        +
                      </button>

                      <button
                        className="customer-remove"
                        onClick={() => removeItem(item.cart_item_id)}
                      >
                        Remove
                      </button>

                    </div>
                  </div>
                ))}

                <div className="customer-total">
                  <h2>Total: ₹{total.toFixed(2)}</h2>

                  <form onSubmit={checkout}>
                    <label>Shipping Address</label>

                    <textarea
                      value={address}
                      onChange={(e) => setAddress(e.target.value)}
                      placeholder="Enter your complete delivery address"
                      required
                    />

                    <button type="submit">
                      Place Order
                    </button>
                  </form>
                </div>
              </>
            )}
          </div>
        )}

        {/* ORDER HISTORY */}
        {section === 'orders' && (
          <div className="customer-panel">

            {orders.length === 0 ? (
              <p>You haven't placed any orders yet.</p>
            ) : (
              orders.map((order) => {
                const orderItems = order.items || []

                const originalTotal = Number(order.total_amount || 0)

                const cancelledAmount = orderItems
                  .filter(
                    (item) =>
                      (item.vendor_status || 'pending') === 'cancelled'
                  )
                  .reduce(
                    (sum, item) => sum + Number(item.subtotal || 0),
                    0
                  )

                const remainingAmount = Math.max(
                  0,
                  originalTotal - cancelledAmount
                )

                const orderStatus = order.status || 'pending'

                return (
                  <article
                    className="customer-order"
                    key={order.order_id}
                  >

                    {/* ORDER HEADER */}
                    <div className="customer-order-heading">
                      <h3>Order #{order.order_id}</h3>

                      <span
                        className={`order-status status-${orderStatus}`}
                      >
                        {orderStatus.replaceAll('_', ' ').toUpperCase()}
                      </span>
                    </div>

                    <p>
                      Date: {order.created_at
                        ? new Date(order.created_at).toLocaleString()
                        : 'N/A'}
                    </p>

                    <p>
                      Address: {order.shipping_address || 'N/A'}
                    </p>

                    {/* INDIVIDUAL PRODUCT STATUS */}
                    {orderItems.map((item, index) => {
                      const itemStatus = item.vendor_status || 'pending'

                      return (
                        <div
                          className="customer-order-item"
                          key={`${item.product_id}-${index}`}
                        >
                          <div className="customer-order-product-details">

                            <strong>
                              {item.product_name} × {item.quantity}
                            </strong>

                            <span
                              className={`order-status status-${itemStatus}`}
                            >
                              {itemStatus.toUpperCase()}
                            </span>

                          </div>

                          <strong>
                            ₹{Number(item.subtotal || 0).toFixed(2)}
                          </strong>
                        </div>
                      )
                    })}

                    {/* ORDER AMOUNT BREAKDOWN */}
                    <div className="customer-order-total">

                      <p>
                        Original Order Total:
                        <strong>
                          {' '}₹{originalTotal.toFixed(2)}
                        </strong>
                      </p>

                      {cancelledAmount > 0 && (
                        <p>
                          Cancelled Amount:
                          <strong>
                            {' '}₹{cancelledAmount.toFixed(2)}
                          </strong>
                        </p>
                      )}

                      <h3>
                        Remaining Order Amount:
                        {' '}₹{remainingAmount.toFixed(2)}
                      </h3>

                      {cancelledAmount > 0 && (
                        <small>
                          Cancelled products are excluded from the remaining
                          order amount. This is a display calculation, not
                          a processed refund.
                        </small>
                      )}

                    </div>

                  </article>
                )
              })
            )}

          </div>
        )}

      </main>
    </div>
  )
}

export default CustomerDashboard

