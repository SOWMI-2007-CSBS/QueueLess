const API_BASE_URL = "https://queueless-backend-hrdn.onrender.com";
async function generateToken() {

    const name = document.getElementById("customerName").value.trim();
    const result = document.getElementById("result");

    if (!name) {
        result.innerText = "Please enter your name!";
        return;
    }

    result.innerHTML = "Generating token...";

    try {
        const response = await fetch(`${API_BASE_URL}/register`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ name: name })
        });

        const data = await response.json();

        if (!response.ok) {
            result.innerText = data.error || "Registration failed";
            return;
        }

        result.innerHTML = `
            <div class="token-card">
                <h2>Token Generated Successfully!</h2>
                <h1>Token No: ${data.token}</h1>
                <h3>Customer: ${data.customer}</h3>
                <p>Status: ${data.status}</p>
                <p>Please wait for your turn.</p>
            </div>
        `;

    } catch (error) {
        result.innerText = "Unable to connect to server!";
        console.error(error);
    }
}
