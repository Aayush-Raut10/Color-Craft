
const form = document.getElementById("generatorForm");
const loading = document.getElementById("loading");
const status = document.getElementById("status");
const button = form.querySelector("button");

form.addEventListener("submit", async (e) => {
    e.preventDefault();

    status.textContent = "";

    button.disabled = true;
    loading.classList.remove("hidden");

    const theme = document.getElementById("theme").value.trim();
    const age = parseInt(document.getElementById("age").value);
    const pages = parseInt(document.getElementById("pages").value);

    try {
        const response = await fetch(
            "/api/v1/colorbook",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    theme,
                    age,
                    pages
                })
            }
        );

        if (!response.ok) {
            let message = "Coloring book generation failed.";

            try {
                const error = await response.json();
                message = error.detail || message;
            } catch {
                // Response was not JSON.
            }

            throw new Error(message);
        }

        const blob = await response.blob();

        const url = window.URL.createObjectURL(blob);

        const a = document.createElement("a");
        a.href = url;
        a.download = "coloring_book.pdf";

        document.body.appendChild(a);
        a.click();
        a.remove();

        window.URL.revokeObjectURL(url);

        status.style.color = "green";
        status.textContent = "Coloring book downloaded successfully!";

    } catch (error) {
        status.style.color = "red";
        status.textContent = error.message;

    } finally {
        loading.classList.add("hidden");
        button.disabled = false;
    }
});
