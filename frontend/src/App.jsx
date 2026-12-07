
import { useEffect, useState } from "react";
import {
    getProducts,
    registerUser,
    loginUser,
    createOrder,
    getMyOrders,
    sendChatMessage
} from "./api";
import "./App.css";

function App() {
    const [orders, setOrders] = useState([]);
    const [showOrders, setShowOrders] = useState(false);
    const [ordersLoading, setOrdersLoading] = useState(false);
    const [ordersError, setOrdersError] = useState("");
    const [products, setProducts] = useState([]);
    const [cart, setCart] = useState([]);
    const [showCart, setShowCart] = useState(false);

    const [user, setUser] = useState(null);
    const [authMode, setAuthMode] = useState(null);
    const [authData, setAuthData] = useState({
        full_name: "",
        email: "",
        password: ""
    });

    const [chatOpen, setChatOpen] = useState(false);
    const [chatInput, setChatInput] = useState("");
    const [chatMessages, setChatMessages] = useState([
        {
            role: "assistant",
            text: "Hello! Welcome to RetailAssist. How can I help you today?"
        }
    ]);
    const [chatLoading, setChatLoading] = useState(false);
    const [chatError, setChatError] = useState("");

    const [authError, setAuthError] = useState("");
    const [authLoading, setAuthLoading] = useState(false);

    const [shippingAddress, setShippingAddress] = useState("");
    const [orderLoading, setOrderLoading] = useState(false);
    const [orderError, setOrderError] = useState("");
    const [orderSuccess, setOrderSuccess] = useState("");

    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        async function loadProducts() {
            try {
                const data = await getProducts();
                setProducts(data);
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }

        loadProducts();
    }, []);

    function addToCart(product) {
        setCart((currentCart) => {
            const existingItem = currentCart.find(
                (item) => item.id === product.id
            );

            if (existingItem) {
                if (existingItem.quantity >= product.available_stock) {
                    return currentCart;
                }

                return currentCart.map((item) =>
                    item.id === product.id
                        ? { ...item, quantity: item.quantity + 1 }
                        : item
                );
            }

            if (product.available_stock <= 0) {
                return currentCart;
            }

            return [...currentCart, { ...product, quantity: 1 }];
        });

        setOrderSuccess("");
        setOrderError("");
    }

    function removeFromCart(productId) {
        setCart((currentCart) =>
            currentCart.filter((item) => item.id !== productId)
        );
        setOrderSuccess("");
    }

    function updateQuantity(productId, change) {
        setCart((currentCart) =>
            currentCart.map((item) => {
                if (item.id !== productId) return item;

                const product = products.find(
                    (p) => p.id === productId
                );

                const newQuantity = item.quantity + change;

                if (newQuantity < 1) return item;

                if (newQuantity > product.available_stock) {
                    return item;
                }

                return { ...item, quantity: newQuantity };
            })
        );

        setOrderSuccess("");
    }

    function openAuth(mode) {
        setAuthMode(mode);
        setAuthError("");
        setAuthData({
            full_name: "",
            email: "",
            password: ""
        });
    }

    function closeAuth() {
        setAuthMode(null);
        setAuthError("");
    }

    function handleInputChange(event) {
        const { name, value } = event.target;

        setAuthData((current) => ({
            ...current,
            [name]: value
        }));
    }

    async function handleAuthSubmit(event) {
        event.preventDefault();
        setAuthError("");
        setAuthLoading(true);

        try {
            let result;

            if (authMode === "register") {
                result = await registerUser(authData);
            } else {
                result = await loginUser({
                    email: authData.email,
                    password: authData.password
                });
            }

            setUser(result.user);
            closeAuth();
        } catch (err) {
            setAuthError(err.message);
        } finally {
            setAuthLoading(false);
        }
    }

    function logout() {
        setUser(null);
        setAuthMode(null);
    }
    async function loadMyOrders() {
        if (!user) return;

        setOrdersLoading(true);
        setOrdersError("");
        setShowOrders(true);
        setShowCart(false);

        try {
            const data = await getMyOrders(user.id);
            setOrders(data);
        } catch (err) {
            setOrdersError(err.message);
        } finally {
            setOrdersLoading(false);
        }
    }
    async function handlePlaceOrder(event) {
        event.preventDefault();

        if (!user) {
            openAuth("login");
            return;
        }

        if (cart.length === 0) {
            setOrderError("Your cart is empty.");
            return;
        }

        setOrderLoading(true);
        setOrderError("");
        setOrderSuccess("");

        try {
            const orderData = {
                user_id: user.id,
                shipping_address: shippingAddress,
                payment_method: "card",
                items: cart.map((item) => ({
                    product_id: item.id,
                    quantity: item.quantity
                }))
            };

            const result = await createOrder(orderData);

            setOrderSuccess(
                `Order placed successfully! Your order number is ${result.order.order_number}`
            );

            setCart([]);
            setShippingAddress("");

            const updatedProducts = await getProducts();
            setProducts(updatedProducts);

        } catch (err) {
            setOrderError(err.message);
        } finally {
            setOrderLoading(false);
        }
    }

    const cartCount = cart.reduce(
        (total, item) => total + item.quantity,
        0
    );

    const cartTotal = cart.reduce(
        (total, item) => total + item.price * item.quantity,
        0
    );

    if (loading) return <h2>Loading products...</h2>;
    if (error) return <h2>{error}</h2>;

    async function handleSendMessage(event) {
        event.preventDefault();

        const question = chatInput.trim();

        if (!question || chatLoading) return;

        setChatInput("");
        setChatError("");

        setChatMessages((current) => [
            ...current,
            { role: "user", text: question }
        ]);

        setChatLoading(true);

        try {
            const result = await sendChatMessage(question);

            setChatMessages((current) => [
                ...current,
                { role: "assistant", text: result.answer }
            ]);
        } catch (err) {
            setChatError(err.message);
        } finally {
            setChatLoading(false);
        }
    }

    return (
        <div className="app">

            <header className="navbar">
                <div>
                    <h1>RetailAssist</h1>
                    <p>Your everyday shopping destination</p>
                </div>

                <div className="nav-actions">
                    <button onClick={() => setShowCart(!showCart)}>
                        Cart ({cartCount})
                    </button>

                    {user ? (
                        <>
                            <span className="welcome-user">
                                Hello, {user.full_name}
                            </span>
                            <button onClick={loadMyOrders}>
                                My Orders
                            </button>
                            <button onClick={logout}>
                                Logout
                            </button>
                        </>
                    ) : (
                        <>
                            <button onClick={() => openAuth("login")}>
                                Login
                            </button>

                            <button onClick={() => openAuth("register")}>
                                Register
                            </button>
                        </>
                    )}
                </div>
            </header>
            {showOrders && (
                <section className="cart-section">
                    <h2>My Orders</h2>

                    <button onClick={() => setShowOrders(false)}>
                        Close
                    </button>

                    {ordersLoading && <p>Loading your orders...</p>}

                    {ordersError && (
                        <p className="auth-error">{ordersError}</p>
                    )}

                    {!ordersLoading && !ordersError && orders.length === 0 && (
                        <p>You haven't placed any orders yet.</p>
                    )}

                    {!ordersLoading && orders.map((order) => (
                        <div className="cart-item" key={order.id}>
                            <div>
                                <strong>{order.order_number}</strong>
                                <p>Status: {order.status}</p>
                                <p>
                                    Date: {new Date(order.created_at).toLocaleDateString("en-IN")}
                                </p>
                            </div>

                            <strong>
                                ₹{Number(order.total_amount).toLocaleString("en-IN")}
                            </strong>
                        </div>
                    ))}
                </section>
            )}
            {authMode && (
                <section className="auth-section">
                    <h2>
                        {authMode === "login"
                            ? "Login to Your Account"
                            : "Create an Account"}
                    </h2>

                    <form onSubmit={handleAuthSubmit}>
                        {authMode === "register" && (
                            <input
                                type="text"
                                name="full_name"
                                placeholder="Full Name"
                                value={authData.full_name}
                                onChange={handleInputChange}
                                required
                            />
                        )}

                        <input
                            type="email"
                            name="email"
                            placeholder="Email Address"
                            value={authData.email}
                            onChange={handleInputChange}
                            required
                        />

                        <input
                            type="password"
                            name="password"
                            placeholder="Password"
                            value={authData.password}
                            onChange={handleInputChange}
                            required
                        />

                        {authError && (
                            <p className="auth-error">{authError}</p>
                        )}

                        <button type="submit" disabled={authLoading}>
                            {authLoading
                                ? "Please wait..."
                                : authMode === "login"
                                    ? "Login"
                                    : "Register"}
                        </button>

                        <button
                            type="button"
                            className="cancel-button"
                            onClick={closeAuth}
                        >
                            Cancel
                        </button>
                    </form>

                    <p>
                        {authMode === "login"
                            ? "Don't have an account?"
                            : "Already have an account?"}

                        <button
                            className="switch-auth"
                            onClick={() =>
                                openAuth(
                                    authMode === "login"
                                        ? "register"
                                        : "login"
                                )
                            }
                        >
                            {authMode === "login" ? " Register" : " Login"}
                        </button>
                    </p>
                </section>
            )}

            {showCart && (
                <section className="cart-section">
                    <h2>Your Shopping Cart</h2>

                    {cart.length === 0 ? (
                        <p>Your cart is empty.</p>
                    ) : (
                        <>
                            {cart.map((item) => (
                                <div className="cart-item" key={item.id}>
                                    <div>
                                        <strong>{item.name}</strong>
                                        <p>
                                            ₹{item.price.toLocaleString("en-IN")}
                                        </p>
                                    </div>

                                    <div className="cart-actions">
                                        <button onClick={() =>
                                            updateQuantity(item.id, -1)
                                        }>
                                            -
                                        </button>

                                        <span>{item.quantity}</span>

                                        <button onClick={() =>
                                            updateQuantity(item.id, 1)
                                        }>
                                            +
                                        </button>

                                        <button onClick={() =>
                                            removeFromCart(item.id)
                                        }>
                                            Remove
                                        </button>
                                    </div>
                                </div>
                            ))}

                            <h3>
                                Total: ₹{cartTotal.toLocaleString("en-IN")}
                            </h3>

                            <form
                                className="checkout-form"
                                onSubmit={handlePlaceOrder}
                            >
                                <h3>Checkout</h3>

                                <label htmlFor="shippingAddress">
                                    Shipping Address
                                </label>

                                <textarea
                                    id="shippingAddress"
                                    value={shippingAddress}
                                    onChange={(event) =>
                                        setShippingAddress(event.target.value)
                                    }
                                    placeholder="Enter your complete delivery address"
                                    required
                                    rows="3"
                                />

                                <p>Payment method: Card (demo)</p>

                                {orderError && (
                                    <p className="auth-error">{orderError}</p>
                                )}

                                <button
                                    type="submit"
                                    disabled={orderLoading || cart.length === 0}
                                >
                                    {orderLoading
                                        ? "Placing Order..."
                                        : user
                                            ? "Place Order"
                                            : "Login to Place Order"}
                                </button>
                            </form>
                        </>
                    )}

                    {orderSuccess && (
                        <p className="order-success">{orderSuccess}</p>
                    )}
                </section>
            )}

            <main className="container">
                <h2>Our Products</h2>

                <div className="product-grid">
                    {products.map((product) => (
                        <div className="product-card" key={product.id}>
                            <div className="product-placeholder">
                                {product.category}
                            </div>

                            <h3>{product.name}</h3>
                            <p>{product.description}</p>

                            <div className="product-footer">
                                <strong>
                                    ₹{product.price.toLocaleString("en-IN")}
                                </strong>

                                <span>
                                    {product.available_stock} in stock
                                </span>
                            </div>

                            <button
                                className="add-button"
                                disabled={
                                    product.available_stock <= 0 ||
                                    (cart.find(item => item.id === product.id)
                                        ?.quantity || 0) >= product.available_stock
                                }
                                onClick={() => addToCart(product)}
                            >
                                Add to Cart
                            </button>
                        </div>
                    ))}
                </div>
            </main>

            {/* Chatbot */}
            <div className="chatbot-container">

                {chatOpen && (
                    <div className="chat-window">

                        <div className="chat-header">
                            <div>
                                <h3>RetailAssist AI</h3>
                                <span>Customer Support</span>
                            </div>

                            <button onClick={() => setChatOpen(false)}>
                                ✕
                            </button>
                        </div>

                        <div className="chat-messages">
                            {chatMessages.map((message, index) => (
                                <div
                                    key={index}
                                    className={`chat-message ${message.role}`}
                                >
                                    {message.text}
                                </div>
                            ))}

                            {chatLoading && (
                                <div className="chat-message assistant">
                                    Thinking...
                                </div>
                            )}

                            {chatError && (
                                <div className="chat-error">
                                    {chatError}
                                </div>
                            )}
                        </div>

                        <form
                            className="chat-input-form"
                            onSubmit={handleSendMessage}
                        >
                            <input
                                type="text"
                                placeholder="Ask me anything..."
                                value={chatInput}
                                onChange={(event) =>
                                    setChatInput(event.target.value)
                                }
                                disabled={chatLoading}
                            />

                            <button
                                type="submit"
                                disabled={chatLoading || !chatInput.trim()}
                            >
                                Send
                            </button>
                        </form>

                    </div>
                )}

                <button
                    className="chat-toggle"
                    onClick={() => setChatOpen(!chatOpen)}
                >
                    {chatOpen ? "Close Chat" : "Chat with us"}
                </button>

            </div>

        </div>
    );
}

export default App;
