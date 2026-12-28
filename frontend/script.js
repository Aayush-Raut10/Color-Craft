const form = document.getElementById("generatorForm");

const loading = document.getElementById("loading");
const status = document.getElementById("status");
const button = form.querySelector("button");

const pdfResult = document.getElementById("pdfResult");
const pdfPreview = document.getElementById("pdfPreview");
const downloadPdf = document.getElementById("downloadPdf");

let currentPdfUrl = null;


// Generate Coloring Book
form.addEventListener("submit", async (event) => {

    event.preventDefault();

    // Clear previous status
    status.textContent = "";
    status.className = "";

    // Hide previous PDF
    pdfResult.classList.add("hidden");

    // Release previous PDF URL
    if (currentPdfUrl) {

        URL.revokeObjectURL(currentPdfUrl);

        currentPdfUrl = null;
    }

    // Disable button and show loading
    button.disabled = true;
    loading.classList.remove("hidden");

    // Get form values
    const theme = document.getElementById("theme").value.trim();

    const age = Number(
        document.getElementById("age").value
    );

    const pages = Number(
        document.getElementById("pages").value
    );

    try {

        // Send request to FastAPI
        const response = await fetch(
            "/api/v1/colorbook",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    theme: theme,
                    age: age,
                    pages: pages
                })
            }
        );

        // Handle API errors
        if (!response.ok) {

            let errorMessage = "Coloring book generation failed.";

            try {
                const errorData = await response.json();

                errorMessage =
                    errorData.detail || errorMessage;

            } catch {
                // Response was not JSON
            }

            throw new Error(errorMessage);
        }

        // Receive PDF binary data
        const pdfBlob = await response.blob();

        // Validate response content
        if (
            pdfBlob.size === 0 ||
            pdfBlob.type !== "application/pdf"
        ) {
            throw new Error(
                "The server did not return a valid PDF."
            );
        }

        // Create a browser-accessible URL
        currentPdfUrl = URL.createObjectURL(pdfBlob);

        // Display PDF preview
        pdfPreview.src = currentPdfUrl;

        // Set download URL
        downloadPdf.href = currentPdfUrl;

        // Display PDF section
        pdfResult.classList.remove("hidden");

        // Success message
        status.textContent =
            "Your coloring book was generated successfully!";

        status.className = "success-message";

    } catch (error) {

        console.error("Generation Error:", error);

        status.textContent = error.message;

        status.className = "error-message";

    } finally {

        // Hide loading
        loading.classList.add("hidden");

        // Enable button
        button.disabled = false;

    }

});


// Release browser memory when leaving the page
window.addEventListener("beforeunload", () => {

    if (currentPdfUrl) {
        URL.revokeObjectURL(currentPdfUrl);
    }

});