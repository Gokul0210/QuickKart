
import { useEffect, useMemo, useState } from 'react'
import './App.css'

import AdminDashboard from './pages/AdminDashboard'
import CustomerDashboard from './pages/CustomerDashboard'
import VendorDashboard from './pages/VendorDashboard'

const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:5000/api'

const categories = [
  'All',
  'Dairy',
  'Staples',
  'Cooking',
  'Snacks',
  'Bakery',
]

const categoryVisuals = {
  Dairy: { emoji: '🥛', color: 'milk' },
  Staples: { emoji: '🌾', color: 'atta' },
  Cooking: { emoji: '🛢️', color: 'oil' },
  Snacks: { emoji: '🍜', color: 'maggi' },
  Bakery: { emoji: '🍞', color: 'bread' },
}

// Calculate the lowest available price
function getBestPrice(product) {
  const prices = (product.prices || [])
    .filter((item) => item.available)
    .map((item) => Number(item.price))
    .filter((price) => Number.isFinite(price))

  return prices.length ? Math.min(...prices) : null
}

// Format UTC timestamp into Indian Standard Time
function formatUpdatedAt(value) {
  if (!value) return 'Not available'

  const date = new Date(value)

  if (Number.isNaN(date.getTime())) {
    return 'Not available'
  }

  return date.toLocaleString('en-IN', {
    timeZone: 'Asia/Kolkata',
    day: '2-digit',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    hour12: true,
  }) + ' IST'
}

function App() {
  // Price comparison states
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('All')
  const [sort, setSort] = useState('default')

  // Price range filter states
  const [minPrice, setMinPrice] = useState('')
  const [maxPrice, setMaxPrice] = useState('')

  // Customer portal state
  const [showCustomerDashboard, setShowCustomerDashboard] =
    useState(false)

  // Vendor portal state
  const [showVendorDashboard, setShowVendorDashboard] =
    useState(false)

  // Admin login states
  const [showAdminLogin, setShowAdminLogin] = useState(false)
  const [adminToken, setAdminToken] = useState('')
  const [adminEmail, setAdminEmail] = useState('')
  const [adminPassword, setAdminPassword] = useState('')
  const [adminError, setAdminError] = useState('')
  const [adminLoading, setAdminLoading] = useState(false)

  // Admin login
  async function handleAdminLogin(e) {
    e.preventDefault()

    setAdminError('')
    setAdminLoading(true)

    try {
      const response = await fetch(`${API}/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email: adminEmail.trim(),
          password: adminPassword,
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.message || 'Login failed')
      }

      if (!data.access_token) {
        throw new Error('Login token was not received.')
      }

      if (data.user?.role !== 'admin') {
        throw new Error('Access denied. Admin account required.')
      }

      setAdminToken(data.access_token)
      setAdminPassword('')
      setShowAdminLogin(false)
      setAdminError('')
    } catch (err) {
      setAdminError(err.message || 'Unable to login.')
    } finally {
      setAdminLoading(false)
    }
  }

  // Fetch price comparison products
  useEffect(() => {
    const fetchProducts = async () => {
      try {
        setLoading(true)
        setError('')

        const response = await fetch(`${API}/products`)

        if (!response.ok) {
          throw new Error(
            'Unable to fetch products from the server.'
          )
        }

        const data = await response.json()

        setProducts(data.products || [])
      } catch (err) {
        setError(err.message || 'Something went wrong.')
      } finally {
        setLoading(false)
      }
    }

    fetchProducts()
  }, [])

  // Search, category filter, price filter and sorting
  const filteredProducts = useMemo(() => {
    let result = products.filter((product) => {
      const searchText = search.toLowerCase()

      const productName = (product.name || '').toLowerCase()
      const productCategory = (product.category || '').toLowerCase()

      const matchesSearch =
        productName.includes(searchText) ||
        productCategory.includes(searchText)

      const matchesCategory =
        category === 'All' || product.category === category

      const bestPrice = getBestPrice(product)

      const matchesMinPrice =
        minPrice === '' ||
        (bestPrice !== null && bestPrice >= Number(minPrice))

      const matchesMaxPrice =
        maxPrice === '' ||
        (bestPrice !== null && bestPrice <= Number(maxPrice))

      return (
        matchesSearch &&
        matchesCategory &&
        matchesMinPrice &&
        matchesMaxPrice
      )
    })

    if (sort === 'low') {
      result = [...result].sort(
        (a, b) =>
          (getBestPrice(a) ?? Infinity) -
          (getBestPrice(b) ?? Infinity)
      )
    }

    if (sort === 'high') {
      result = [...result].sort(
        (a, b) =>
          (getBestPrice(b) ?? -Infinity) -
          (getBestPrice(a) ?? -Infinity)
      )
    }

    return result
  }, [products, search, category, sort, minPrice, maxPrice])

  // Clear all filters
  function clearFilters() {
    setSearch('')
    setCategory('All')
    setSort('default')
    setMinPrice('')
    setMaxPrice('')
  }

  // Admin dashboard
  if (adminToken) {
    return (
      <AdminDashboard
        token={adminToken}
        onBack={() => setAdminToken('')}
      />
    )
  }

  // Customer dashboard
  if (showCustomerDashboard) {
    return (
      <CustomerDashboard
        onBack={() => setShowCustomerDashboard(false)}
      />
    )
  }

  // Vendor dashboard
  if (showVendorDashboard) {
    return (
      <VendorDashboard
        onBack={() => setShowVendorDashboard(false)}
      />
    )
  }

  // Loading state
  if (loading) {
    return (
      <div className="loading">
        Loading QuickKart products...
      </div>
    )
  }

  // Error state
  if (error) {
    return (
      <div className="error">
        <div>
          <h2>Unable to load products</h2>
          <p>{error}</p>
          <p>
            Make sure the Flask backend is running on port 5000.
          </p>

          <button onClick={() => window.location.reload()}>
            Retry
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="app">

      {/* Navigation */}
      <header className="navbar">
        <a className="brand" href="#home">
          <span className="brand-icon">🛒</span>
          <span>
            Quick<span className="brand-green">Kart</span>
          </span>
        </a>

        <nav className="nav-links">
          <a className="active" href="#home">Home</a>
          <a href="#products">Compare Prices</a>
          <a href="#about">About</a>

          <button
            className="admin-login-link"
            onClick={() => setShowCustomerDashboard(true)}
          >
            Customer Login
          </button>

          <button
            className="admin-login-link"
            onClick={() => setShowVendorDashboard(true)}
          >
            Vendor Login
          </button>

          <button
            className="admin-login-link"
            onClick={() => {
              setAdminError('')
              setShowAdminLogin(true)
            }}
          >
            Admin Login
          </button>
        </nav>

        <div className="nav-tag">
          <span className="live-dot"></span>
          Smart Price Comparison
        </div>
      </header>

      <main>

        {/* Hero section */}
        <section className="hero" id="home">
          <div className="hero-content">
            <span className="eyebrow">
              SMART GROCERY SHOPPING
            </span>

            <h1>
              Shop Smarter.
              <br />
              <span>Save More.</span>
            </h1>

            <p>
              Compare grocery prices across multiple platforms
              and find the best deals before you buy.
            </p>

            <a href="#products" className="hero-button">
              Explore Products <span>→</span>
            </a>
          </div>

          <div className="hero-visual">
            <div className="hero-circle"></div>
            <div className="hero-basket">🛍️</div>

            <div className="floating-card">
              <span>Best Price Found</span>
              <strong>Save More ₹</strong>
              <small>Compare before you shop!</small>
            </div>
          </div>
        </section>

        {/* Price comparison */}
        <section className="search-section" id="products">

          <div className="section-heading">
            <div>
              <span className="eyebrow">
                PRICE COMPARISON
              </span>

              <h2>Find the Best Grocery Deals</h2>

              <p>
                Compare prices from your favourite shopping platforms.
              </p>
            </div>

            <span className="product-count">
              {filteredProducts.length} Products
            </span>
          </div>

          {/* Search and sorting */}
          <div className="search-toolbar">
            <div className="search-box">
              <span>⌕</span>

              <input
                type="text"
                placeholder="Search milk, rice, oil, noodles..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />

              {search && (
                <button onClick={() => setSearch('')}>
                  ✕
                </button>
              )}
            </div>

            <select
              value={sort}
              onChange={(e) => setSort(e.target.value)}
              aria-label="Sort products"
            >
              <option value="default">Sort: Default</option>
              <option value="low">Price: Low to High</option>
              <option value="high">Price: High to Low</option>
            </select>
          </div>

          {/* Category filters */}
          <div className="categories">
            {categories.map((item) => (
              <button
                key={item}
                className={
                  category === item
                    ? 'category active-category'
                    : 'category'
                }
                onClick={() => setCategory(item)}
              >
                {item}
              </button>
            ))}
          </div>

          {/* Price range filters */}
          <div
            className="price-range-filter"
            style={{
              display: 'flex',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: '12px',
              margin: '20px 0',
              padding: '16px',
              background: '#ffffff',
              border: '1px solid #e5e7eb',
              borderRadius: '12px',
            }}
          >
            <strong style={{ color: '#263b32' }}>
              Filter by best price:
            </strong>

            <label style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              Minimum ₹
              <input
                type="number"
                min="0"
                step="1"
                placeholder="0"
                value={minPrice}
                onChange={(e) => setMinPrice(e.target.value)}
                style={{
                  width: '110px',
                  padding: '9px',
                  border: '1px solid #d1d5db',
                  borderRadius: '7px',
                }}
              />
            </label>

            <label style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              Maximum ₹
              <input
                type="number"
                min="0"
                step="1"
                placeholder="No limit"
                value={maxPrice}
                onChange={(e) => setMaxPrice(e.target.value)}
                style={{
                  width: '110px',
                  padding: '9px',
                  border: '1px solid #d1d5db',
                  borderRadius: '7px',
                }}
              />
            </label>

            <button
              type="button"
              onClick={() => {
                setMinPrice('')
                setMaxPrice('')
              }}
              style={{
                padding: '9px 14px',
                border: '1px solid #159765',
                borderRadius: '7px',
                background: '#ecfdf5',
                color: '#087c50',
                cursor: 'pointer',
              }}
            >
              Clear Price
            </button>
          </div>

          {/* Product cards */}
          <div className="product-grid">
            {filteredProducts.map((product) => {
              const availablePrices = (product.prices || []).filter(
                (item) => item.available
              )

              const bestPrice = getBestPrice(product)

              const bestPlatform = availablePrices.find(
                (item) => Number(item.price) === bestPrice
              )

              const visual = categoryVisuals[product.category] || {
                emoji: '🛒',
                color: 'milk',
              }

              return (
                <article
                  className="product-card"
                  key={product.id}
                >

                  {/* Product image */}
                  <div className={`product-image ${visual.color}`}>
                    {product.image_url ? (
                      <img
                        src={product.image_url}
                        alt={product.name}
                        className="actual-product-image"
                        onError={(e) => {
                          e.currentTarget.style.display = 'none'
                        }}
                      />
                    ) : (
                      <span className="product-emoji">
                        {visual.emoji}
                      </span>
                    )}

                    <span className="quantity">
                      {product.quantity}
                    </span>
                  </div>

                  <div className="product-info">

                    <span className="product-category">
                      {product.category}
                    </span>

                    <h3>{product.name}</h3>

                    {/* Best price */}
                    <div className="best-price">
                      <div>
                        <span className="price-label">
                          BEST PRICE
                        </span>

                        <strong>
                          {bestPrice !== null
                            ? `₹${bestPrice.toFixed(2)}`
                            : 'Unavailable'}
                        </strong>
                      </div>

                      <span className="best-badge">
                        {bestPlatform
                          ? `Lowest on ${bestPlatform.platform}`
                          : 'Currently unavailable'}
                      </span>
                    </div>

                    {/* Platform prices */}
                    <div className="price-list">

                      {(product.prices || []).map((item) => {
                        const isLowest =
                          item.available &&
                          bestPrice !== null &&
                          Number(item.price) === bestPrice

                        const discount = Number(item.discount || 0)

                        return (
                          <div
                            className="price-row"
                            key={item.platform}
                          >

                            <div className="price-row-main">
                              <span className="platform-name">
                                {item.platform}
                              </span>

                              {item.available ? (
                                <div className="platform-price-details">
                                  <strong
                                    className={isLowest ? 'lowest' : ''}
                                  >
                                    ₹{Number(item.price).toFixed(2)}
                                  </strong>

                                  {isLowest && (
                                    <span className="lowest-label">
                                      Best price
                                    </span>
                                  )}
                                </div>
                              ) : (
                                <span className="unavailable">
                                  Out of stock
                                </span>
                              )}
                            </div>

                            <div className="platform-extra">

                              <span>
                                Availability:{' '}
                                {item.available
                                  ? 'In stock'
                                  : 'Out of stock'}
                              </span>

                              {item.available && (
                                <span>
                                  Delivery:{' '}
                                  {item.delivery_time || 'Not available'}
                                </span>
                              )}

                              <span>
                                {discount > 0
                                  ? `Discount: ${discount}% off`
                                  : 'No discount'}
                              </span>

                              <span>
                                Last updated:{' '}
                                {formatUpdatedAt(item.updated_at)}
                              </span>

                            </div>

                          </div>
                        )
                      })}

                    </div>

                    <p className="updated">
                      Demo data · Not live platform pricing
                    </p>

                  </div>
                </article>
              )
            })}
          </div>

          {/* Empty search result */}
          {filteredProducts.length === 0 && (
            <div className="empty-state">
              <span>🔎</span>
              <h3>No products found</h3>
              <p>
                Try another product name, category or price range.
              </p>

              <button onClick={clearFilters}>
                Clear Filters
              </button>
            </div>
          )}

        </section>
      </main>

      {/* Footer */}
      <footer id="about">
        <a className="brand footer-brand" href="#home">
          🛒 Quick<span className="brand-green">Kart</span>
        </a>

        <p>Compare prices. Shop smarter. Save more.</p>

        <small>
          © 2026 QuickKart. Educational project.
        </small>
      </footer>

      {/* Admin login popup */}
      {showAdminLogin && (
        <div className="admin-login-overlay">
          <form
            className="admin-login-card"
            onSubmit={handleAdminLogin}
          >

            <button
              type="button"
              className="admin-login-close"
              onClick={() => {
                setShowAdminLogin(false)
                setAdminError('')
                setAdminPassword('')
              }}
            >
              ×
            </button>

            <h2>Admin Login</h2>
            <p>Sign in to manage QuickKart.</p>

            {adminError && (
              <div className="admin-login-error">
                {adminError}
              </div>
            )}

            <label>Email Address</label>

            <input
              type="email"
              value={adminEmail}
              onChange={(e) => setAdminEmail(e.target.value)}
              placeholder="Enter admin email"
              required
            />

            <label>Password</label>

            <input
              type="password"
              value={adminPassword}
              onChange={(e) => setAdminPassword(e.target.value)}
              placeholder="Enter password"
              required
            />

            <button
              type="submit"
              disabled={adminLoading}
            >
              {adminLoading ? 'Signing in...' : 'Login'}
            </button>

          </form>
        </div>
      )}

    </div>
  )
}

export default App

