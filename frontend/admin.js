const API_BASE_URL = "https://queueless-backend-hrdn.onrender.com";
let allQueueCustomers = [];

function getAdminHeaders() {
    return {
        "Authorization": `Bearer ${sessionStorage.getItem("adminToken")}`
    };
}
async function loadQueue() {
    const table = document.getElementById("queueTable");
    const total = document.getElementById("totalCount");
    const waiting = document.getElementById("waitingCount");
    const serving = document.getElementById("servingCount");
    const completed = document.getElementById("completedCount");
    const message = document.getElementById("message");

    try {
        const response = await fetch(`${API_BASE_URL}/queue`, {
    headers: getAdminHeaders()
});

        if (!response.ok) {
            throw new Error("Queue loading failed");
        }

        const customers = await response.json();
        allQueueCustomers = customers;

        const waitingCustomers = customers.filter(
            customer => customer.status === "Waiting"
        );

        const servingCustomers = customers.filter(
            customer => customer.status === "Serving"
        );

        const historyResponse = await fetch(
    `${API_BASE_URL}/history`,
    {
        headers: getAdminHeaders()
    }
);

        if (!historyResponse.ok) {
            throw new Error("History loading failed");
        }

        const history = await historyResponse.json();

        const completedCustomers = history.filter(
            customer => customer.status === "Completed"
        );
        // Calculate queue progress
const totalQueueCustomers = customers.length;

const completedInQueue = customers.filter(
    customer => customer.status === "Completed"
).length;

let progress = 0;

if (totalQueueCustomers > 0) {
    progress = Math.round(
        (completedInQueue / totalQueueCustomers) * 100
    );
}

document.getElementById("progressFill").style.width =
    progress + "%";

document.getElementById("progressText").innerText =
    progress + "% Queue Progress";

        total.innerText = customers.length + history.length;
        waiting.innerText = waitingCustomers.length;
        serving.innerText = servingCustomers.length;
        completed.innerText = completedCustomers.length;

        // Currently serving customer
        const servingCustomer = servingCustomers[0];
        const display = document.getElementById("currentServing");

        if (servingCustomer) {
            display.innerText =
                "Now Serving: Token " +
                servingCustomer.token + " - " +
                servingCustomer.name;

            localStorage.setItem("servingMessage", display.innerText);
        } else {
            display.innerText = "No customer currently being served";
            localStorage.removeItem("servingMessage");
        }

        // Customer queue with search
searchQueue();

        message.innerText = "Queue updated successfully!";

    } catch (error) {
        message.innerText = "Unable to connect to backend or load history!";
    }
}


// Call Next Customer
async function callNextCustomer() {
    const display = document.getElementById("currentServing");
    const button = document.querySelector(".call-btn");

    button.disabled = true;

    try {
        const response = await fetch(
    `${API_BASE_URL}/call-next`,
    {
        method: "POST",
        headers: getAdminHeaders()
    }
);

        const data = await response.json();

        if (!response.ok) {
            display.innerText = data.message;
            return;
        }

        await loadQueue();

    } catch (error) {
        display.innerText = "Unable to connect to backend!";
    } finally {
        button.disabled = false;
    }
}


// Restore message after page reload
const savedMessage = localStorage.getItem("servingMessage");

if (savedMessage) {
    document.getElementById("currentServing").innerText = savedMessage;
}


// Reset Queue
async function resetQueue() {

    const confirmReset = confirm(
        "Are you sure you want to reset the queue? Old records will be saved in history."
    );

    if (!confirmReset) {
        return;
    }

    try {
       const response = await fetch(
    `${API_BASE_URL}/reset-queue`,
    {
        method: "POST",
        headers: getAdminHeaders()
    }
);

        const data = await response.json();
        

        if (!response.ok) {
            alert(data.error || "Queue reset failed!");
            return;
        }

        alert("Queue reset successfully!");
        localStorage.removeItem("servingMessage");
        await loadQueue();

    } catch (error) {
        alert("Unable to connect to backend!");
    }
}

function searchQueue() {
    const searchTerm = document
        .getElementById("queueSearch")
        .value
        .trim()
        .toLowerCase();

    const filteredCustomers = allQueueCustomers.filter(customer =>
        String(customer.name).toLowerCase().includes(searchTerm) ||
        String(customer.token).includes(searchTerm)
    );

    const table = document.getElementById("queueTable");
    table.innerHTML = "";

    if (filteredCustomers.length === 0) {
        table.innerHTML = `
            <tr>
                <td colspan="3">No matching customers found</td>
            </tr>
        `;
        return;
    }

    filteredCustomers.forEach(customer => {
        let statusClass = "waiting";

        if (customer.status === "Serving") {
            statusClass = "serving";
        } else if (customer.status === "Completed") {
            statusClass = "completed";
        }

        const row = document.createElement("tr");

        row.innerHTML = `
            <td>${customer.token}</td>
            <td>${customer.name}</td>
            <td>
                <span class="status-badge ${statusClass}">
                    ${customer.status}
                </span>
            </td>
        `;

        table.appendChild(row);
    });
}
// Load queue when page opens
loadQueue();
setInterval(loadQueue, 5000);
function logoutAdmin() {
    sessionStorage.removeItem("adminToken");
    window.location.href = "login.html";
}
