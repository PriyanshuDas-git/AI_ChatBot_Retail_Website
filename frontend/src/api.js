
const API_URL = "http://127.0.0.1:8000";

export async function getProducts() {
    const response = await fetch(`${API_URL}/api/products/`);

    if (!response.ok) {
        throw new Error("Failed to fetch products");
    }

    return response.json();
}

export async function registerUser(userData) {
    const response = await fetch(`${API_URL}/api/auth/register`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(userData)
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Registration failed");
    }

    return data;
}

export async function loginUser(credentials) {
    const response = await fetch(`${API_URL}/api/auth/login`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(credentials)
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Login failed");
    }

    return data;
}


export async function createOrder(orderData) {
    const response = await fetch(`${API_URL}/api/orders/`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(orderData)
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Order creation failed");
    }

    return data;
}

export async function getMyOrders(userId) {
    const response = await fetch(
        `${API_URL}/api/orders/?user_id=${userId}`
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Failed to fetch orders");
    }

    return data;
}

export async function sendChatMessage(question) {
    const response = await fetch(`${API_URL}/api/chat/`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ question })
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Chat request failed");
    }

    return data;
}

