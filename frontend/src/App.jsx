import { useEffect, useState } from 'react'






import './App.css'

const API = `${import.meta.env.VITE_API_BASE_URL || ''}/api`

const emptyProduct = {
  name: '',
  category: '',
  barcode: '',
  price: '',
  unit: '',
}

const emptyAdjustment = {
  stock: '',
  movement_type: 'IN',
  quantity: '',
  reason: '',
}

const emptySupplier = {
  name: '',
  phone: '',
  email: '',
  address: '',
}

const emptyPurchaseItem = {
  product: '',
  quantity: 1,
  unit_cost: '',
}

function getList(data) {
  if (Array.isArray(data)) return data
  if (Array.isArray(data?.results)) return data.results
  if (Array.isArray(data?.value)) return data.value
  return []
}

function money(value) {
  return `₹${Number(value || 0).toFixed(2)}`
}

function date(value, includeTime = false) {
  if (!value) return '—'
  return new Date(value).toLocaleString('en-IN', includeTime
    ? { dateStyle: 'medium', timeStyle: 'short' }
    : { dateStyle: 'medium' })
}



function SidebarLink({ page, children, activePage, navigate }) {
  return (
    <button
      className={`nav-item ${activePage === page ? 'active' : ''}`}
      onClick={() => navigate(page)}
    >
      {children}
    </button>
  )
}

function App({ username = 'Store Admin' }) {
  const isDemo = username === 'inventrack_demo'
  const [activePage, setActivePage] = useState('dashboard')

  const [dashboard, setDashboard] = useState(null)
  const [products, setProducts] = useState([])
  const [categories, setCategories] = useState([])
  const [movements, setMovements] = useState([])

  const [customers, setCustomers] = useState([])
  const [orders, setOrders] = useState([])
  const [orderCustomer, setOrderCustomer] = useState('')
  const [orderItems, setOrderItems] = useState([
    { product: '', quantity: 1 },
  ])

  const [suppliers, setSuppliers] = useState([])
  const [purchases, setPurchases] = useState([])
  const [purchaseSupplier, setPurchaseSupplier] = useState('')
  const [purchaseItems, setPurchaseItems] = useState([
    { ...emptyPurchaseItem },
  ])

  const [search, setSearch] = useState('')
  const [supplierSearch, setSupplierSearch] = useState('')
  const [purchaseSearch, setPurchaseSearch] = useState('')

  const [form, setForm] = useState(emptyProduct)
  const [adjustmentForm, setAdjustmentForm] = useState(emptyAdjustment)
  const [supplierForm, setSupplierForm] = useState(emptySupplier)

  const [editingId, setEditingId] = useState(null)
  const [editingSupplierId, setEditingSupplierId] = useState(null)

  const [showForm, setShowForm] = useState(false)
  const [showSupplierForm, setShowSupplierForm] = useState(false)
  const [showPurchaseForm, setShowPurchaseForm] = useState(false)

  const [loading, setLoading] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [adjustingStock, setAdjustingStock] = useState(false)
  const [completingOrderId, setCompletingOrderId] = useState(null)
  const [receivingPurchaseId, setReceivingPurchaseId] = useState(null)

  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function apiRequest(url, options = {}) {
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    })

    const data = await response.json().catch(() => null)

    if (!response.ok) {
      const detail =
        data?.detail ||
        data?.error ||
        Object.entries(data || {})
          .map(([key, value]) => {
            const formatted = Array.isArray(value)
              ? value.join(', ')
              : typeof value === 'object'
                ? JSON.stringify(value)
                : String(value)
            return `${key}: ${formatted}`
          })
          .join(', ')

      throw new Error(detail || `Request failed (${response.status})`)
    }

    return data
  }

  function clearNotices() {
    setError('')
    setMessage('')
  }

  async function loadDashboard() {
    try {
      setLoading(true)
      setError('')
      const data = await apiRequest(`${API}/inventory/dashboard/`)
      setDashboard(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function loadProducts() {
    try {
      setLoading(true)
      setError('')

      const [productData, categoryData] = await Promise.all([
        apiRequest(`${API}/products/`),
        apiRequest(`${API}/categories/`),
      ])

      setProducts(getList(productData))
      setCategories(getList(categoryData))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function loadInventory() {
    try {
      setLoading(true)
      setError('')

      const [dashboardData, movementData] = await Promise.all([
        apiRequest(`${API}/inventory/dashboard/`),
        apiRequest(`${API}/inventory/movements/`),
      ])

      setDashboard(dashboardData)
      setMovements(getList(movementData))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function loadOrders() {
    try {
      setLoading(true)
      setError('')

      const [orderData, customerData, productData] = await Promise.all([
        apiRequest(`${API}/orders/orders/`),
        apiRequest(`${API}/orders/customers/`),
        apiRequest(`${API}/products/`),
      ])

      setOrders(getList(orderData))
      setCustomers(getList(customerData))
      setProducts(getList(productData))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function loadSuppliers() {
    try {
      setLoading(true)
      setError('')
      const data = await apiRequest(`${API}/suppliers/`)
      setSuppliers(getList(data))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function loadPurchases() {
    try {
      setLoading(true)
      setError('')

      const [purchaseData, supplierData, productData] = await Promise.all([
        apiRequest(`${API}/purchases/`),
        apiRequest(`${API}/suppliers/`),
        apiRequest(`${API}/products/`),
      ])

      setPurchases(getList(purchaseData))
      setSuppliers(getList(supplierData))
      setProducts(getList(productData))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function refreshCurrentPage() {
    if (activePage === 'dashboard') await loadDashboard()
    if (activePage === 'products') await loadProducts()
    if (activePage === 'inventory') await loadInventory()
    if (activePage === 'orders') await loadOrders()
    if (activePage === 'purchases') await loadPurchases()
    if (activePage === 'suppliers') await loadSuppliers()
  }

  useEffect(() => {
    const task = window.setTimeout(() => {
      refreshCurrentPage()
    }, 0)

    return () => window.clearTimeout(task)
    // The selected page is the intended trigger for refreshing its data.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activePage])

  function navigate(page) {
    setActivePage(page)
    clearNotices()
    setSearch('')
    setSupplierSearch('')
    setPurchaseSearch('')
  }

  // PRODUCTS

  function openAddForm() {
    setForm(emptyProduct)
    setEditingId(null)
    clearNotices()
    setShowForm(true)
  }

  function openEditForm(product) {
    setForm({
      name: product.name || '',
      category: String(product.category || ''),
      barcode: product.barcode || '',
      price: product.price || '',
      unit: product.unit || '',
    })
    setEditingId(product.id)
    clearNotices()
    setShowForm(true)
  }

  async function handleProductSubmit(event) {
    event.preventDefault()
    clearNotices()

    const payload = {
      ...form,
      category: Number(form.category),
      price: form.price,
    }

    try {
      setSubmitting(true)

      const url = editingId
        ? `${API}/products/${editingId}/`
        : `${API}/products/`

      await apiRequest(url, {
        method: editingId ? 'PATCH' : 'POST',
        body: JSON.stringify(payload),
      })

      setShowForm(false)
      setForm(emptyProduct)
      setEditingId(null)
      setMessage(editingId
        ? 'Product updated successfully.'
        : 'Product added successfully.')

      await loadProducts()
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  async function handleDeleteProduct(product) {
    if (!window.confirm(`Delete ${product.name}?`)) return

    clearNotices()

    try {
      await apiRequest(`${API}/products/${product.id}/`, {
        method: 'DELETE',
      })
      setMessage('Product deleted successfully.')
      await loadProducts()
    } catch (err) {
      setError(err.message)
    }
  }

  const filteredProducts = products.filter((product) =>
    (product.name || '').toLowerCase().includes(search.toLowerCase()) ||
    (product.barcode || '').toLowerCase().includes(search.toLowerCase())
  )

  // INVENTORY

  async function handleStockAdjustment(event) {
    event.preventDefault()
    clearNotices()
    setAdjustingStock(true)

    try {
      await apiRequest(`${API}/inventory/adjustments/`, {
        method: 'POST',
        body: JSON.stringify({
          ...adjustmentForm,
          stock: Number(adjustmentForm.stock),
          quantity: Number(adjustmentForm.quantity),
        }),
      })

      setMessage(adjustmentForm.movement_type === 'IN'
        ? 'Stock added successfully.'
        : 'Stock reduced successfully.')

      setAdjustmentForm(emptyAdjustment)
      await loadInventory()
    } catch (err) {
      setError(err.message)
    } finally {
      setAdjustingStock(false)
    }
  }

  // ORDERS

  function addOrderItem() {
    setOrderItems((current) => [
      ...current,
      { product: '', quantity: 1 },
    ])
  }

  function updateOrderItem(index, field, value) {
    setOrderItems((current) =>
      current.map((item, i) =>
        i === index ? { ...item, [field]: value } : item
      )
    )
  }

  function removeOrderItem(index) {
    setOrderItems((current) => current.filter((_, i) => i !== index))
  }

  async function handleCreateOrder(event) {
    event.preventDefault()
    clearNotices()

    const validItems = orderItems.filter(
      (item) => item.product && Number(item.quantity) > 0
    )

    if (!orderCustomer) {
      setError('Please select a customer.')
      return
    }

    if (validItems.length === 0) {
      setError('Add at least one valid product.')
      return
    }

    try {
      setSubmitting(true)

      await apiRequest(`${API}/orders/orders/`, {
        method: 'POST',
        body: JSON.stringify({
          customer: Number(orderCustomer),
          items: validItems.map((item) => ({
            product: Number(item.product),
            quantity: Number(item.quantity),
          })),
        }),
      })

      setOrderCustomer('')
      setOrderItems([{ product: '', quantity: 1 }])
      setMessage('Order created. Complete it to deduct stock.')
      await loadOrders()
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  async function handleCompleteOrder(orderId) {
    clearNotices()

    try {
      setCompletingOrderId(orderId)

      const result = await apiRequest(
        `${API}/orders/orders/${orderId}/complete/`,
        { method: 'POST' }
      )

      setMessage(result.message || 'Order completed successfully.')
      await loadOrders()
      await loadDashboard()
    } catch (err) {
      setError(err.message)
    } finally {
      setCompletingOrderId(null)
    }
  }

  // SUPPLIERS

  function openAddSupplier() {
    setSupplierForm(emptySupplier)
    setEditingSupplierId(null)
    clearNotices()
    setShowSupplierForm(true)
  }

  function openEditSupplier(supplier) {
    setSupplierForm({
      name: supplier.name || '',
      phone: supplier.phone || '',
      email: supplier.email || '',
      address: supplier.address || '',
    })
    setEditingSupplierId(supplier.id)
    clearNotices()
    setShowSupplierForm(true)
  }

  async function handleSupplierSubmit(event) {
    event.preventDefault()
    clearNotices()

    try {
      setSubmitting(true)

      const url = editingSupplierId
        ? `${API}/suppliers/${editingSupplierId}/`
        : `${API}/suppliers/`

      await apiRequest(url, {
        method: editingSupplierId ? 'PATCH' : 'POST',
        body: JSON.stringify(supplierForm),
      })

      setShowSupplierForm(false)
      setSupplierForm(emptySupplier)
      setMessage(editingSupplierId
        ? 'Supplier updated successfully.'
        : 'Supplier added successfully.')

      await loadSuppliers()
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  const filteredSuppliers = suppliers.filter((supplier) =>
    `${supplier.name} ${supplier.phone} ${supplier.email}`
      .toLowerCase()
      .includes(supplierSearch.toLowerCase())
  )

  // PURCHASES

  function addPurchaseItem() {
    setPurchaseItems((current) => [
      ...current,
      { ...emptyPurchaseItem },
    ])
  }

  function updatePurchaseItem(index, field, value) {
    setPurchaseItems((current) =>
      current.map((item, i) =>
        i === index ? { ...item, [field]: value } : item
      )
    )
  }

  function removePurchaseItem(index) {
    setPurchaseItems((current) => current.filter((_, i) => i !== index))
  }

  function getPurchaseTotal() {
    return purchaseItems.reduce(
      (total, item) =>
        total + Number(item.quantity || 0) * Number(item.unit_cost || 0),
      0
    )
  }

  async function handleCreatePurchase(event) {
    event.preventDefault()
    clearNotices()

    const validItems = purchaseItems.filter(
      (item) =>
        item.product &&
        Number(item.quantity) > 0 &&
        Number(item.unit_cost) >= 0 &&
        item.unit_cost !== ''
    )

    if (!purchaseSupplier) {
      setError('Please select a supplier.')
      return
    }

    if (validItems.length === 0) {
      setError('Add at least one valid purchase item.')
      return
    }

    try {
      setSubmitting(true)

      await apiRequest(`${API}/purchases/`, {
        method: 'POST',
        body: JSON.stringify({
          supplier: Number(purchaseSupplier),
          items: validItems.map((item) => ({
            product: Number(item.product),
            quantity: Number(item.quantity),
            unit_cost: Number(item.unit_cost),
          })),
        }),
      })

      setShowPurchaseForm(false)
      setPurchaseSupplier('')
      setPurchaseItems([{ ...emptyPurchaseItem }])
      setMessage('Purchase created successfully. Receive it to increase stock.')
      await loadPurchases()
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  async function handleReceivePurchase(purchaseId) {
    if (!window.confirm(
      `Receive purchase #${purchaseId}? This will increase inventory stock.`
    )) return

    clearNotices()

    try {
      setReceivingPurchaseId(purchaseId)

      const result = await apiRequest(
        `${API}/purchases/${purchaseId}/receive/`,
        { method: 'POST' }
      )

      setMessage(result.message || 'Purchase received. Inventory updated.')
      await loadPurchases()
      await loadDashboard()
    } catch (err) {
      setError(err.message)
    } finally {
      setReceivingPurchaseId(null)
    }
  }

  const filteredPurchases = purchases.filter((purchase) =>
    ` ${purchase.id} ${purchase.supplier_name || ''}`
      .toLowerCase()
      .includes(purchaseSearch.toLowerCase())
  )

  // SIDEBAR

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">I</div>
          <div>
            <h2>InvenTrack</h2>
            <span>Management System</span>
          </div>
        </div>

        <p className="menu-label">MAIN MENU</p>

        <nav>
          <SidebarLink page="dashboard" activePage={activePage} navigate={navigate}>Dashboard</SidebarLink>
          <SidebarLink page="products" activePage={activePage} navigate={navigate}>Products</SidebarLink>
          <SidebarLink page="inventory" activePage={activePage} navigate={navigate}>Inventory</SidebarLink>
          <SidebarLink page="orders" activePage={activePage} navigate={navigate}>Orders</SidebarLink>
          <SidebarLink page="purchases" activePage={activePage} navigate={navigate}>Purchases</SidebarLink>
          <SidebarLink page="suppliers" activePage={activePage} navigate={navigate}>Suppliers</SidebarLink>
        </nav>

        <div className="sidebar-bottom">
          <div className="user-avatar">HT</div>
          <div>
            <strong>{isDemo ? 'Demo Viewer' : username}</strong>
            <span>{isDemo ? 'Read-only access' : 'Administrator'}</span>
          </div>
        </div>
      </aside>

      <main className="main-content">
        {isDemo && <div className="message success-message">Demo mode · Read-only access. You can explore the system, but changes are disabled.</div>}
        {error && <div className="message error-message">{error}</div>}
        {message && <div className="message success-message">{message}</div>}

        {/* DASHBOARD */}

        {activePage === 'dashboard' && (
          <>
            {loading || !dashboard ? (
              <p className="loading">Loading dashboard...</p>
            ) : (
              <>
                <header className="topbar">
                  <div>
                    <h1>Dashboard</h1>
                    <p>Welcome back! Here's your store overview.</p>
                  </div>
                  <div className="topbar-right">
                    <span className="status-dot"></span>
                    System Online
                  </div>
                </header>

                <section className="stats-grid">
                  <div className="stat-card">
                    <div className="stat-icon purple">DB</div>
                    <p>Total Products</p>
                    <h2>{dashboard.total_products}</h2>
                    <span>Products registered</span>
                  </div>
                  <div className="stat-card">
                    <div className="stat-icon blue">IN</div>
                    <p>Total Stock</p>
                    <h2>{dashboard.total_stock}</h2>
                    <span>Units in inventory</span>
                  </div>
                  <div className="stat-card">
                    <div className="stat-icon green">OR</div>
                    <p>Total Orders</p>
                    <h2>{dashboard.total_orders}</h2>
                    <span>Orders recorded</span>
                  </div>
                  <div className="stat-card">
                    <div className="stat-icon orange">PU</div>
                    <p>Total Purchases</p>
                    <h2>{dashboard.total_purchases}</h2>
                    <span>Purchases recorded</span>
                  </div>
                </section>

                <section className="content-grid">
                  <div className="panel inventory-panel">
                    <div className="panel-heading">
                      <div>
                        <h3>Inventory Overview</h3>
                        <p>Current stock information</p>
                      </div>
                      <span className="tag">All products</span>
                    </div>

                    <div className="table-wrapper">
                      <table>
                        <thead>
                          <tr>
                            <th>PRODUCT</th>
                            <th>QUANTITY</th>
                            <th>REORDER LEVEL</th>
                            <th>STATUS</th>
                          </tr>
                        </thead>
                        <tbody>
                          {(dashboard.inventory || []).map((item) => (
                            <tr key={item.id}>
                              <td>
                                <strong>{item.product__name}</strong>
                                <small>{item.product__category__name}</small>
                              </td>
                              <td>{item.quantity} {item.product__unit}</td>
                              <td>{item.reorder_level} {item.product__unit}</td>
                              <td>
                                <span className={`badge ${
                                  item.quantity <= item.reorder_level ? 'low' : 'healthy'
                                }`}>
                                  {item.quantity <= item.reorder_level ? 'Low Stock' : 'In Stock'}
                                </span>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>

                  <div className="panel alerts-panel">
                    <div className="panel-heading">
                      <div>
                        <h3>Low Stock Alerts</h3>
                        <p>Products needing attention</p>
                      </div>
                      <span className="alert-count">{dashboard.low_stock_count}</span>
                    </div>

                    {(dashboard.low_stock_items || []).length === 0 ? (
                      <div className="empty-state">
                        <div className="empty-icon">✓</div>
                        <strong>All stocks are healthy!</strong>
                        <p>No products are below their reorder level.</p>
                      </div>
                    ) : (
                      dashboard.low_stock_items.map((item) => (
                        <div className="activity-item" key={item.id}>
                          <div className="activity-details">
                            <strong>{item.product__name}</strong>
                            <span>
                              {item.quantity} units remaining · Reorder at {item.reorder_level}
                            </span>
                          </div>
                          <span className="badge low">Low Stock</span>
                        </div>
                      ))
                    )}
                  </div>
                </section>

                <section className="panel activity-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Recent Activity</h3>
                      <p>Latest store transactions</p>
                    </div>
                  </div>

                  {(dashboard.recent_activity || []).length === 0 ? (
                    <div className="empty-state">
                      <strong>No recent activity</strong>
                      <p>Store transactions will appear here.</p>
                    </div>
                  ) : (
                    dashboard.recent_activity.map((activity) => (
                      <div className="activity-item" key={`${activity.type}-${activity.id}`}>
                        <div className={`activity-icon ${activity.type}`}>
                          {activity.type === 'purchase'
                            ? 'PU'
                            : activity.type === 'adjustment' ? 'ST' : 'OR'}
                        </div>
                        <div className="activity-details">
                          <strong>{activity.title}</strong>
                          <span>{activity.description}</span>
                        </div>
                        <span className="activity-success">
                          {activity.type === 'purchase'
                            ? activity.status === 'received' ? 'Stock increased' : 'Pending'
                            : activity.type === 'adjustment'
                              ? activity.status === 'IN' ? 'Stock added' : 'Stock reduced'
                              : activity.status === 'completed' ? 'Stock deducted' : activity.status}
                        </span>
                      </div>
                    ))
                  )}
                </section>
              </>
            )}
          </>
        )}

        {/* PRODUCTS */}

        {activePage === 'products' && (
          <>
            <header className="topbar">
              <div>
                <h1>Products</h1>
                <p>Manage your store products.</p>
              </div>
              {!isDemo && <button className="primary-button" onClick={openAddForm}>+ Add Product</button>}
            </header>

            <section className="panel products-panel">
              <div className="products-toolbar">
                <div>
                  <h3>All Products</h3>
                  <p>{products.length} products registered</p>
                </div>
                <input
                  className="search-input"
                  placeholder="Search name or barcode..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                />
              </div>

              {loading ? <p className="loading">Loading products...</p> : (
                <div className="table-wrapper">
                  <table>
                    <thead>
                      <tr>
                        <th>PRODUCT</th><th>CATEGORY</th><th>BARCODE</th>
                        <th>PRICE</th><th>UNIT</th><th>ACTIONS</th>
                      </tr>
                    </thead>
                    <tbody>
                      {filteredProducts.map((product) => (
                        <tr key={product.id}>
                          <td><strong>{product.name}</strong></td>
                          <td>{product.category_name}</td>
                          <td>{product.barcode}</td>
                          <td>{money(product.price)}</td>
                          <td>{product.unit}</td>
                          <td>
                            <div className="action-buttons">
                              {!isDemo && <>
                                <button className="edit-button" onClick={() => openEditForm(product)}>Edit</button>
                                <button className="delete-button" onClick={() => handleDeleteProduct(product)}>Delete</button>
                              </>}
                            </div>
                          </td>
                        </tr>
                      ))}
                      {filteredProducts.length === 0 && (
                        <tr><td colSpan="6" className="no-data">No products found.</td></tr>
                      )}
                    </tbody>
                  </table>
                </div>
              )}
            </section>

            {!isDemo && showForm && (
              <div className="form-overlay">
                <form className="product-form" onSubmit={handleProductSubmit}>
                  <div className="form-heading">
                    <div>
                      <h2>{editingId ? 'Edit Product' : 'Add Product'}</h2>
                      <p>Enter the product details below.</p>
                    </div>
                    <button type="button" className="close-button" onClick={() => setShowForm(false)}>×</button>
                  </div>

                  <label>Product Name</label>
                  <input required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Enter product name" />

                  <label>Category</label>
                  <select required value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                    <option value="">Select category</option>
                    {categories.map((category) => (
                      <option key={category.id} value={category.id}>{category.name}</option>
                    ))}
                  </select>

                  <label>Barcode</label>
                  <input required value={form.barcode} onChange={(e) => setForm({ ...form, barcode: e.target.value })} placeholder="Enter barcode" />

                  <label>Price (₹)</label>
                  <input required type="number" min="0.01" step="0.01" value={form.price} onChange={(e) => setForm({ ...form, price: e.target.value })} />

                  <label>Unit</label>
                  <input required value={form.unit} onChange={(e) => setForm({ ...form, unit: e.target.value })} placeholder="kg, litre, piece" />

                  <div className="form-actions">
                    <button type="button" className="cancel-button" onClick={() => setShowForm(false)}>Cancel</button>
                    <button type="submit" className="primary-button" disabled={submitting}>
                      {submitting ? 'Saving...' : editingId ? 'Save Changes' : 'Add Product'}
                    </button>
                  </div>
                </form>
              </div>
            )}
          </>
        )}

        {/* INVENTORY */}

        {activePage === 'inventory' && (
          <>
            <header className="topbar">
              <div>
                <h1>Inventory</h1>
                <p>Monitor and manage your stock levels.</p>
              </div>
              <button className="primary-button" onClick={loadInventory}>Refresh Stock</button>
            </header>

            {loading || !dashboard ? <p className="loading">Loading inventory...</p> : (
              <>
                <section className="stats-grid">
                  <div className="stat-card">
                    <div className="stat-icon purple">DB</div>
                    <p>Total Products</p><h2>{dashboard.total_products}</h2><span>Products tracked</span>
                  </div>
                  <div className="stat-card">
                    <div className="stat-icon blue">IN</div>
                    <p>Total Stock</p><h2>{dashboard.total_stock}</h2><span>Units available</span>
                  </div>
                  <div className="stat-card">
                    <div className="stat-icon orange">!</div>
                    <p>Low Stock Items</p><h2>{dashboard.low_stock_count}</h2><span>Need restocking</span>
                  </div>
                  <div className="stat-card">
                    <div className="stat-icon green">✓</div>
                    <p>Stock Movements</p><h2>{movements.length}</h2><span>Recorded movements</span>
                  </div>
                </section>

                {!isDemo && <section className="panel products-panel">
                  <div className="panel-heading">
                    <div><h3>Stock Adjustment</h3><p>Add new stock or reduce existing stock.</p></div>
                  </div>

                  <form className="adjustment-form" onSubmit={handleStockAdjustment}>
                    <div className="adjustment-grid">
                      <div className="form-field">
                        <label>Select Product</label>
                        <select required value={adjustmentForm.stock} onChange={(e) => setAdjustmentForm({ ...adjustmentForm, stock: e.target.value })}>
                          <option value="">Choose a product</option>
                          {(dashboard.inventory || []).map((item) => (
                            <option key={item.id} value={item.id}>
                              {item.product__name} ({item.quantity} {item.product__unit})
                            </option>
                          ))}
                        </select>
                      </div>
                      <div className="form-field">
                        <label>Adjustment Type</label>
                        <select value={adjustmentForm.movement_type} onChange={(e) => setAdjustmentForm({ ...adjustmentForm, movement_type: e.target.value })}>
                          <option value="IN">Add Stock</option>
                          <option value="OUT">Reduce Stock</option>
                        </select>
                      </div>
                      <div className="form-field">
                        <label>Quantity</label>
                        <input required type="number" min="1" value={adjustmentForm.quantity} onChange={(e) => setAdjustmentForm({ ...adjustmentForm, quantity: e.target.value })} placeholder="Enter quantity" />
                      </div>
                      <div className="form-field">
                        <label>Reason</label>
                        <input required maxLength="255" value={adjustmentForm.reason} onChange={(e) => setAdjustmentForm({ ...adjustmentForm, reason: e.target.value })} placeholder="Reason for adjustment" />
                      </div>
                    </div>
                    <button className="primary-button" type="submit" disabled={adjustingStock}>
                      {adjustingStock ? 'Processing...' : adjustmentForm.movement_type === 'IN' ? '+ Add Stock' : '- Reduce Stock'}
                    </button>
                  </form>
                </section>}

                <section className="panel products-panel">
                  <div className="panel-heading">
                    <div><h3>Stock Overview</h3><p>Current quantity and reorder levels.</p></div>
                    <span className="tag">{(dashboard.inventory || []).length} products</span>
                  </div>
                  <div className="table-wrapper">
                    <table>
                      <thead><tr><th>PRODUCT</th><th>CATEGORY</th><th>QUANTITY</th><th>REORDER LEVEL</th><th>STATUS</th></tr></thead>
                      <tbody>
                        {(dashboard.inventory || []).map((item) => (
                          <tr key={item.id}>
                            <td><strong>{item.product__name}</strong></td>
                            <td>{item.product__category__name}</td>
                            <td>{item.quantity} {item.product__unit}</td>
                            <td>{item.reorder_level} {item.product__unit}</td>
                            <td><span className={`badge ${item.quantity <= item.reorder_level ? 'low' : 'healthy'}`}>{item.quantity <= item.reorder_level ? 'Low Stock' : 'In Stock'}</span></td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </section>

                <section className="panel products-panel">
                  <div className="panel-heading">
                    <div><h3>Stock Movement History</h3><p>Track all stock additions and reductions.</p></div>
                    <span className="tag">{movements.length} movements</span>
                  </div>
                  <div className="table-wrapper">
                    <table>
                      <thead><tr><th>PRODUCT</th><th>TYPE</th><th>QUANTITY</th><th>REASON</th><th>DATE</th></tr></thead>
                      <tbody>
                        {movements.map((movement) => (
                          <tr key={movement.id}>
                            <td><strong>{movement.product_name}</strong></td>
                            <td><span className={`badge ${movement.movement_type === 'IN' ? 'healthy' : 'low'}`}>{movement.movement_type === 'IN' ? 'Stock Added' : 'Stock Reduced'}</span></td>
                            <td>{movement.movement_type === 'IN' ? '+' : '-'}{movement.quantity}</td>
                            <td>{movement.reason}</td>
                            <td>{date(movement.created_at, true)}</td>
                          </tr>
                        ))}
                        {movements.length === 0 && <tr><td colSpan="5" className="no-data">No stock movements recorded yet.</td></tr>}
                      </tbody>
                    </table>
                  </div>
                </section>
              </>
            )}
          </>
        )}

        {/* ORDERS */}

        {activePage === 'orders' && (
          <>
            <header className="topbar">
              <div><h1>Orders</h1><p>Create customer orders and manage order completion.</p></div>
            </header>

            {!isDemo && <section className="panel products-panel">
              <div className="products-toolbar">
                <div><h3>Create New Order</h3><p>Select a customer and add products.</p></div>
              </div>

              <form className="order-form" onSubmit={handleCreateOrder}>
                <div className="form-field">
                  <label>Customer</label>
                  <select required value={orderCustomer} onChange={(e) => setOrderCustomer(e.target.value)}>
                    <option value="">Select customer</option>
                    {customers.map((customer) => <option key={customer.id} value={customer.id}>{customer.name} ({customer.phone})</option>)}
                  </select>
                </div>

                <h4>Order Items</h4>
                {orderItems.map((item, index) => {
                  const selectedProduct = products.find((p) => String(p.id) === String(item.product))
                  return (
                    <div className="order-item-row" key={index}>
                      <div className="form-field">
                        <label>Product</label>
                        <select required value={item.product} onChange={(e) => updateOrderItem(index, 'product', e.target.value)}>
                          <option value="">Select product</option>
                          {products.map((product) => <option key={product.id} value={product.id}>{product.name} — {money(product.price)}/{product.unit}</option>)}
                        </select>
                      </div>
                      <div className="form-field">
                        <label>Quantity</label>
                        <input required type="number" min="1" value={item.quantity} onChange={(e) => updateOrderItem(index, 'quantity', e.target.value)} />
                      </div>
                      <div className="order-item-total">
                        <label>Subtotal</label>
                        <strong>{money(Number(selectedProduct?.price || 0) * Number(item.quantity || 0))}</strong>
                      </div>
                      {orderItems.length > 1 && <button type="button" className="delete-button" onClick={() => removeOrderItem(index)}>Remove</button>}
                    </div>
                  )
                })}

                <button type="button" className="edit-button" onClick={addOrderItem}>+ Add Another Product</button>

                <div className="order-total">
                  <span>Order Total</span>
                  <strong>{money(orderItems.reduce((total, item) => {
                    const product = products.find((p) => String(p.id) === String(item.product))
                    return total + Number(product?.price || 0) * Number(item.quantity || 0)
                  }, 0))}</strong>
                </div>

                <div className="form-actions">
                  <button type="submit" className="primary-button" disabled={submitting || loading}>{submitting ? 'Creating...' : 'Create Order'}</button>
                </div>
              </form>
            </section>}

            <section className="panel products-panel">
              <div className="products-toolbar">
                <div><h3>Order History</h3><p>{orders.length} orders recorded</p></div>
              </div>
              {loading ? <p className="loading">Loading orders...</p> : (
                <div className="table-wrapper">
                  <table>
                    <thead><tr><th>ORDER</th><th>CUSTOMER</th><th>DATE</th><th>ITEMS</th><th>TOTAL</th><th>STATUS</th><th>ACTION</th></tr></thead>
                    <tbody>
                      {orders.map((order) => (
                        <tr key={order.id}>
                          <td><strong>#{order.id}</strong></td>
                          <td>{order.customer_name}</td>
                          <td>{date(order.created_at)}</td>
                          <td>{(order.items || []).map((item) => <div key={item.id}>{item.product_name} × {item.quantity}</div>)}</td>
                          <td>{money(order.total_amount)}</td>
                          <td><span className={`badge ${order.status === 'completed' ? 'healthy' : order.status === 'cancelled' ? 'low' : 'pending'}`}>{order.status}</span></td>
                          <td>
                            {order.status === 'pending' && !isDemo ? (
                              <button className="primary-button" disabled={completingOrderId === order.id} onClick={() => handleCompleteOrder(order.id)}>
                                {completingOrderId === order.id ? 'Processing...' : 'Complete'}
                              </button>
                            ) : <span className="order-finished">{order.status === 'pending' ? 'Demo · Read only' : order.stock_deducted ? 'Stock deducted' : 'No deduction'}</span>}
                          </td>
                        </tr>
                      ))}
                      {orders.length === 0 && <tr><td colSpan="7" className="no-data">No orders found.</td></tr>}
                    </tbody>
                  </table>
                </div>
              )}
            </section>
          </>
        )}

        {/* SUPPLIERS */}

        {activePage === 'suppliers' && (
          <>
            <header className="topbar">
              <div><h1>Suppliers</h1><p>Manage the businesses that supply your products.</p></div>
              {!isDemo && <button className="primary-button" onClick={openAddSupplier}>+ Add Supplier</button>}
            </header>

            <section className="stats-grid">
              <div className="stat-card">
                <div className="stat-icon purple">SU</div>
                <p>Total Suppliers</p><h2>{suppliers.length}</h2><span>Registered suppliers</span>
              </div>
              <div className="stat-card">
                <div className="stat-icon blue">PU</div>
                <p>Total Purchases</p><h2>{purchases.length}</h2><span>Recorded purchases</span>
              </div>
            </section>

            <section className="panel products-panel">
              <div className="products-toolbar">
                <div><h3>Supplier Directory</h3><p>{filteredSuppliers.length} suppliers</p></div>
                <input className="search-input" placeholder="Search suppliers..." value={supplierSearch} onChange={(e) => setSupplierSearch(e.target.value)} />
              </div>

              {loading ? <p className="loading">Loading suppliers...</p> : (
                <div className="table-wrapper">
                  <table>
                    <thead><tr><th>SUPPLIER</th><th>PHONE</th><th>EMAIL</th><th>ADDRESS</th><th>ACTIONS</th></tr></thead>
                    <tbody>
                      {filteredSuppliers.map((supplier) => (
                        <tr key={supplier.id}>
                          <td><strong>{supplier.name}</strong></td>
                          <td>{supplier.phone}</td>
                          <td>{supplier.email || '—'}</td>
                          <td>{supplier.address || '—'}</td>
                          <td>{!isDemo && <button className="edit-button" onClick={() => openEditSupplier(supplier)}>Edit</button>}</td>
                        </tr>
                      ))}
                      {filteredSuppliers.length === 0 && <tr><td colSpan="5" className="no-data">No suppliers found. Add your first supplier.</td></tr>}
                    </tbody>
                  </table>
                </div>
              )}
            </section>

            {!isDemo && showSupplierForm && (
              <div className="form-overlay">
                <form className="product-form" onSubmit={handleSupplierSubmit}>
                  <div className="form-heading">
                    <div><h2>{editingSupplierId ? 'Edit Supplier' : 'Add Supplier'}</h2><p>Enter supplier contact details.</p></div>
                    <button type="button" className="close-button" onClick={() => setShowSupplierForm(false)}>×</button>
                  </div>

                  <label>Supplier Name</label>
                  <input required maxLength="150" value={supplierForm.name} onChange={(e) => setSupplierForm({ ...supplierForm, name: e.target.value })} placeholder="Enter supplier name" />

                  <label>Phone Number</label>
                  <input required maxLength="15" value={supplierForm.phone} onChange={(e) => setSupplierForm({ ...supplierForm, phone: e.target.value })} placeholder="Enter phone number" />

                  <label>Email</label>
                  <input type="email" value={supplierForm.email} onChange={(e) => setSupplierForm({ ...supplierForm, email: e.target.value })} placeholder="supplier@example.com" />

                  <label>Address</label>
                  <textarea rows="3" value={supplierForm.address} onChange={(e) => setSupplierForm({ ...supplierForm, address: e.target.value })} placeholder="Supplier address" />

                  <div className="form-actions">
                    <button type="button" className="cancel-button" onClick={() => setShowSupplierForm(false)}>Cancel</button>
                    <button type="submit" className="primary-button" disabled={submitting}>{submitting ? 'Saving...' : editingSupplierId ? 'Save Changes' : 'Add Supplier'}</button>
                  </div>
                </form>
              </div>
            )}
          </>
        )}

        {/* PURCHASES */}

        {activePage === 'purchases' && (
          <>
            <header className="topbar">
              <div><h1>Purchases</h1><p>Record supplier purchases and receive stock into inventory.</p></div>
              {!isDemo && <button className="primary-button" onClick={() => {
                setPurchaseSupplier('')
                setPurchaseItems([{ ...emptyPurchaseItem }])
                clearNotices()
                setShowPurchaseForm(true)
              }}>+ Create Purchase</button>}
            </header>

            <section className="stats-grid">
              <div className="stat-card">
                <div className="stat-icon purple">PU</div>
                <p>Total Purchases</p><h2>{purchases.length}</h2><span>Purchase records</span>
              </div>
              <div className="stat-card">
                <div className="stat-icon green">✓</div>
                <p>Received</p><h2>{purchases.filter((p) => p.stock_added).length}</h2><span>Stock added to inventory</span>
              </div>
              <div className="stat-card">
                <div className="stat-icon orange">•</div>
                <p>Pending</p><h2>{purchases.filter((p) => !p.stock_added).length}</h2><span>Awaiting receiving</span>
              </div>
              <div className="stat-card">
                <div className="stat-icon blue">₹</div>
                <p>Total Purchase Value</p><h2>{money(purchases.reduce((sum, p) => sum + Number(p.total_amount || 0), 0))}</h2><span>Recorded purchase value</span>
              </div>
            </section>

            <section className="panel products-panel">
              <div className="products-toolbar">
                <div><h3>Purchase History</h3><p>{filteredPurchases.length} purchases recorded</p></div>
                <input className="search-input" placeholder="Search purchase or supplier..." value={purchaseSearch} onChange={(e) => setPurchaseSearch(e.target.value)} />
              </div>

              {loading ? <p className="loading">Loading purchases...</p> : (
                <div className="table-wrapper">
                  <table>
                    <thead><tr><th>PURCHASE</th><th>SUPPLIER</th><th>DATE</th><th>ITEMS</th><th>TOTAL</th><th>STATUS</th><th>ACTION</th></tr></thead>
                    <tbody>
                      {filteredPurchases.map((purchase) => (
                        <tr key={purchase.id}>
                          <td><strong>#{purchase.id}</strong></td>
                          <td>{purchase.supplier_name}</td>
                          <td>{date(purchase.created_at)}</td>
                          <td>
                            {(purchase.items || []).map((item) => (
                              <div key={item.id}>{item.product_name} × {item.quantity} {item.product_unit || ''}</div>
                            ))}
                          </td>
                          <td>{money(purchase.total_amount)}</td>
                          <td><span className={`badge ${purchase.stock_added ? 'healthy' : 'pending'}`}>{purchase.stock_added ? 'Received' : 'Pending'}</span></td>
                          <td>
                            {purchase.stock_added ? (
                              <span className="order-finished">Stock added</span>
                            ) : isDemo ? (
                              <span className="order-finished">Demo · Read only</span>
                            ) : (
                              <button className="primary-button" disabled={receivingPurchaseId === purchase.id} onClick={() => handleReceivePurchase(purchase.id)}>
                                {receivingPurchaseId === purchase.id ? 'Receiving...' : 'Receive Stock'}
                              </button>
                            )}
                          </td>
                        </tr>
                      ))}
                      {filteredPurchases.length === 0 && <tr><td colSpan="7" className="no-data">No purchases found. Create your first purchase.</td></tr>}
                    </tbody>
                  </table>
                </div>
              )}
            </section>

            {!isDemo && showPurchaseForm && (
              <div className="form-overlay">
                <form className="product-form purchase-form" onSubmit={handleCreatePurchase}>
                  <div className="form-heading">
                    <div><h2>Create Purchase</h2><p>Record products purchased from a supplier.</p></div>
                    <button type="button" className="close-button" onClick={() => setShowPurchaseForm(false)}>×</button>
                  </div>

                  <label>Supplier</label>
                  <select required value={purchaseSupplier} onChange={(e) => setPurchaseSupplier(e.target.value)}>
                    <option value="">Select supplier</option>
                    {suppliers.map((supplier) => <option key={supplier.id} value={supplier.id}>{supplier.name} — {supplier.phone}</option>)}
                  </select>

                  <h3 className="purchase-items-heading">Purchase Items</h3>

                  {purchaseItems.map((item, index) => (
                    <div className="purchase-line" key={index}>
                      <div className="form-field">
                        <label>Product</label>
                        <select required value={item.product} onChange={(e) => updatePurchaseItem(index, 'product', e.target.value)}>
                          <option value="">Select product</option>
                          {products.map((product) => <option key={product.id} value={product.id}>{product.name} ({product.unit})</option>)}
                        </select>
                      </div>

                      <div className="form-field">
                        <label>Quantity</label>
                        <input required type="number" min="1" step="1" value={item.quantity} onChange={(e) => updatePurchaseItem(index, 'quantity', e.target.value)} />
                      </div>

                      <div className="form-field">
                        <label>Unit Cost (₹)</label>
                        <input required type="number" min="0" step="0.01" value={item.unit_cost} onChange={(e) => updatePurchaseItem(index, 'unit_cost', e.target.value)} placeholder="0.00" />
                      </div>

                      {purchaseItems.length > 1 && <button type="button" className="delete-button remove-purchase-item" onClick={() => removePurchaseItem(index)}>Remove</button>}
                    </div>
                  ))}

                  <button type="button" className="edit-button" onClick={addPurchaseItem}>+ Add Another Product</button>

                  <div className="order-total">
                    <span>Purchase Total</span>
                    <strong>{money(getPurchaseTotal())}</strong>
                  </div>

                  <p className="purchase-note">Creating a purchase does not change stock immediately. Use Receive Stock after the goods arrive.</p>

                  <div className="form-actions">
                    <button type="button" className="cancel-button" onClick={() => setShowPurchaseForm(false)}>Cancel</button>
                    <button type="submit" className="primary-button" disabled={submitting || suppliers.length === 0 || products.length === 0}>
                      {submitting ? 'Creating...' : 'Create Purchase'}
                    </button>
                  </div>

                  {suppliers.length === 0 && <p className="form-hint">Add a supplier before creating a purchase.</p>}
                  {products.length === 0 && <p className="form-hint">Add a product before creating a purchase.</p>}
                </form>
              </div>
            )}
          </>
        )}

        <footer>InvenTrack · Inventory &amp; Order Management System</footer>
      </main>
    </div>
  )
}

export default App


