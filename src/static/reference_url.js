document.addEventListener("DOMContentLoaded", () => {

    const button = document.getElementById(
        "fetch-metadata-button"
    );

    const urlInput = document.getElementById(
        "publication_url"
    );

    const status = document.getElementById(
        "metadata-status"
    );

    if (!button || !urlInput || !status) {
        return;
    }

    // Connect retrieved metadata to the existing reference form.
    const fieldIds = {
        citation_key: "citation_key",
        type: "type",
        author: "author",
        title: "title",
        year: "year",
        publication: "publication",
    };

    function showStatus(message, type) {
        status.textContent = message;
        status.className =
            `metadata-status metadata-status--${type}`;
    }

    button.addEventListener("click", async () => {

        const publicationUrl = urlInput.value.trim();

        if (!publicationUrl) {
            showStatus(
                "Please enter a publication URL.",
                "error"
            );

            urlInput.focus();
            return;
        }

        button.disabled = true;
        button.textContent = "Fetching metadata...";

        showStatus(
            "Retrieving publication information...",
            "loading"
        );

        try {

            const response = await fetch(
                button.dataset.endpoint,
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json",
                    },

                    body: JSON.stringify({
                        url: publicationUrl,
                    }),
                }
            );

            const result = await response.json().catch(() => null);

            if (
                !response.ok ||
                !result ||
                !result.success ||
                !result.metadata
            ) {
                throw new Error(
                    result?.message ||
                    "Publication information could not be retrieved."
                );
            }

            const metadata = result.metadata;

            // Fill the current form fields with retrieved information.
            Object.entries(fieldIds).forEach(
                ([fieldName, elementId]) => {

                    const field = document.getElementById(elementId);

                    if (!field) {
                        return;
                    }

                    const value = metadata[fieldName];

                    field.value =
                        value === undefined || value === null
                            ? ""
                            : String(value);
                }
            );

            // These fields are required by the existing reference form.
            const requiredFields = [
                "type",
                "author",
                "title",
                "year",
            ];

            const missingFields = requiredFields.filter(
                field => !String(metadata[field] ?? "").trim()
            );

            if (missingFields.length > 0) {

                showStatus(
                    "Some information could not be retrieved. " +
                    "Please complete the missing fields before saving.",
                    "warning"
                );

            } else {

                showStatus(
                    "Information retrieved successfully. " +
                    "Review and edit the information before saving.",
                    "success"
                );
            }

        } catch (error) {

            showStatus(
                error.message ||
                "An error occurred while retrieving publication information.",
                "error"
            );

        } finally {

            button.disabled = false;
            button.textContent = "Fetch metadata";
        }
    });
});