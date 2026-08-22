const API = "";


async function checkHealth() {

    const healthElement =
        document.getElementById("health");

    try {

        const response =
            await fetch(`${API}/health`);

        if (!response.ok) {
            throw new Error("Server unavailable");
        }

        healthElement.textContent =
            "● System Online";

    } catch (error) {

        healthElement.textContent =
            "● System Offline";
    }
}


async function loadEmails() {

    try {

        const response =
            await fetch(`${API}/emails`);

        const emails =
            await response.json();

        updateStats(emails);

        renderEmails(emails);

    } catch (error) {

        console.error(
            "Failed to load emails:",
            error
        );
    }
}


function updateStats(emails) {

    document.getElementById(
        "total-count"
    ).textContent = emails.length;


    document.getElementById(
        "completed-count"
    ).textContent =
        emails.filter(
            email => email.status === "completed"
        ).length;


    document.getElementById(
        "review-count"
    ).textContent =
        emails.filter(
            email => email.status === "human_review"
        ).length;


    document.getElementById(
        "failed-count"
    ).textContent =
        emails.filter(
            email => email.status === "failed"
        ).length;
}


function renderEmails(emails) {

    const tableBody =
        document.getElementById(
            "email-table-body"
        );

    tableBody.innerHTML = "";


    if (emails.length === 0) {

        tableBody.innerHTML = `
            <tr>
                <td colspan="6">
                    No emails processed yet.
                </td>
            </tr>
        `;

        return;
    }


    emails.forEach(email => {

        const row =
            document.createElement("tr");


        row.innerHTML = `
            <td>${email.id}</td>

            <td>
                ${escapeHtml(email.subject)}
            </td>

            <td>
                <span class="badge">
                    ${escapeHtml(email.intent || "N/A")}
                </span>
            </td>

            <td>
                ${
                    email.confidence !== null
                        ? `${Math.round(email.confidence * 100)}%`
                        : "N/A"
                }
            </td>

            <td>
                <span class="badge">
                    ${escapeHtml(email.status)}
                </span>
            </td>

            <td>
                ${escapeHtml(email.action || "N/A")}
            </td>
        `;


        tableBody.appendChild(row);
    });
}


function escapeHtml(value) {

    if (!value) {
        return "";
    }


    return value
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}


document
    .getElementById("email-form")
    .addEventListener(
        "submit",
        async (event) => {

            event.preventDefault();


            const sender =
                document.getElementById(
                    "sender"
                ).value;


            const subject =
                document.getElementById(
                    "subject"
                ).value;


            const body =
                document.getElementById(
                    "body"
                ).value;


            const result =
                document.getElementById(
                    "result"
                );


            result.classList.remove(
                "hidden"
            );


            result.textContent =
                "Processing email...";


            try {

                const response =
                    await fetch(
                        `${API}/emails/process`,
                        {
                            method: "POST",

                            headers: {
                                "Content-Type":
                                    "application/json"
                            },

                            body: JSON.stringify({
                                sender,
                                subject,
                                body
                            })
                        }
                    );


                const data =
                    await response.json();


                if (!response.ok) {
                    throw new Error(
                        data.detail ||
                        "Processing failed"
                    );
                }


                result.innerHTML = `
                    <strong>
                        ${escapeHtml(data.intent)}
                    </strong>

                    <br>

                    Confidence:
                    ${Math.round(
                        data.confidence * 100
                    )}%

                    <br>

                    Status:
                    ${escapeHtml(data.status)}

                    <br>

                    Action:
                    ${escapeHtml(data.action)}

                    <br>

                    ${escapeHtml(
                        data.action_result
                    )}
                `;


                document
                    .getElementById("email-form")
                    .reset();


                await loadEmails();

            } catch (error) {

                result.textContent =
                    `Error: ${error.message}`;
            }
        }
    );


document
    .getElementById("refresh-button")
    .addEventListener(
        "click",
        loadEmails
    );


checkHealth();

loadEmails();
