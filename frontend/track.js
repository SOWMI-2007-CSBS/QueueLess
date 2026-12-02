const API_BASE_URL = "https://queueless-backend-hrdn.onrender.com";
let trackingInterval = null;
let previousStatus = null;
let currentToken = null;

async function updateTracking(token) {
    const result = document.getElementById("result");

    try {
        const response = await fetch(
            `${API_BASE_URL}/track/${token}`
        );

        const data = await response.json();

        if (!response.ok) {
            result.innerText = data.error || "Token not found!";
            return;
        }

        // Detect when customer status changes
        let notification = "";
        console.log("Previous Status:", previousStatus);
console.log("Current Status:", data.status);

        if (data.status === "Serving" && previousStatus !== "Serving") {
    notification = "🎉 YOUR TURN! Your token is now being served!";
    console.log("NOTIFICATION TRIGGERED!");
}

console.log("Notification value:", notification);

        // Update previous status
        previousStatus = data.status;

        // Display tracking details and notification
        result.innerHTML = `
    ${notification ? `
        <div style="
            background: #16a34a;
            color: white;
            padding: 18px;
            margin: 15px auto;
            border-radius: 12px;
            text-align: center;
            font-size: 18px;
            font-weight: bold;
        ">
            ${notification}
        </div>
    ` : ""}

    <div class="tracking-card">
        <h2>Your Queue Details</h2>
        <h1>Token ${data.token}</h1>
        <h3>Customer: ${data.name}</h3>
        <h3>Status: ${data.status}</h3>
        <p>People ahead: ${data.people_ahead}</p>
        <p>Currently Serving:
            ${data.currently_serving ?? "None"}
        </p>
        <p>Auto-refreshing every 5 seconds</p>
    </div>
`;

    } catch (error) {
        result.innerText = "Unable to connect to server!";
    }
}


function trackToken() {
    const token = document
        .getElementById("tokenNumber")
        .value.trim();

    const result = document.getElementById("result");

    if (!token || Number(token) < 1) {
        result.innerText =
            "Please enter a valid token number!";
        return;
    }

    // Stop previous tracking
    if (trackingInterval !== null) {
        clearInterval(trackingInterval);
    }

    currentToken = token;
    previousStatus = null;

    // Start tracking
    updateTracking(token);

    // Refresh every 5 seconds
    trackingInterval = setInterval(() => {
        updateTracking(currentToken);
    }, 5000);
}
