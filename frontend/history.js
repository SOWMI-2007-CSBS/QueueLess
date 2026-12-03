const API_BASE_URL = "https://queueless-backend-hrdn.onrender.com";
async function loadHistory() {
    const table = document.getElementById("historyTable");

    try {
       const response = await fetch(
    `${API_BASE_URL}/history`,
    {
        headers: {
            "Authorization": `Bearer ${sessionStorage.getItem("adminToken")}`
        }
    }
);

        const history = await response.json();

        if (!response.ok) {
            table.innerHTML = "<tr><td colspan='4'>Unable to load history</td></tr>";
            return;
        }

        if (history.length === 0) {
            table.innerHTML = "<tr><td colspan='4'>No previous records found</td></tr>";
            return;
        }

        table.innerHTML = "";

        history.forEach(customer => {
            const row = document.createElement("tr");

            [
                customer.token,
                customer.name,
                customer.status,
                customer.created_at
            ].forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value ?? "";
                row.appendChild(cell);
            });

            table.appendChild(row);
        });

    } catch (error) {
        table.innerHTML = "<tr><td colspan='4'>Unable to connect to server</td></tr>";
    }
}

loadHistory();
