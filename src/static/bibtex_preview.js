(() => {
  const layout = document.querySelector(".export-layout");
  const form = document.querySelector("#bibtex-export-form");
  if (!layout || !form) {
    return;
  }

  const checkboxes = Array.from(
    form.querySelectorAll('input[name="reference_ids"]'),
  );
  const referenceItems = Array.from(form.querySelectorAll(".reference-item"));
  const count = document.querySelector("#selection-count");
  const preview = document.querySelector("#bibtex-preview");
  const emptyMessage = document.querySelector("#bibtex-preview-empty");
  const selectAllButton = document.querySelector("#select-all-references");
  const clearAllButton = document.querySelector("#clear-all-references");
  const pagination = document.querySelector("#reference-pagination");
  const previousPageButton = document.querySelector("#previous-reference-page");
  const nextPageButton = document.querySelector("#next-reference-page");
  const pageStatus = document.querySelector("#reference-page-status");
  const pageSize = 5;
  const pageCount = Math.ceil(referenceItems.length / pageSize);
  let currentPage = 1;
  let latestRequest = 0;
  let activeRequest;

  function showPage(page) {
    currentPage = Math.max(1, Math.min(page, pageCount));
    const firstItemIndex = (currentPage - 1) * pageSize;
    referenceItems.forEach((item, index) => {
      item.hidden = index < firstItemIndex || index >= firstItemIndex + pageSize;
    });

    if (pageCount > 1) {
      pagination.hidden = false;
      pageStatus.textContent = `Page ${currentPage} of ${pageCount}`;
      previousPageButton.disabled = currentPage === 1;
      nextPageButton.disabled = currentPage === pageCount;
    }
  }

  function updateSelectionState() {
    const selectedCount = checkboxes.filter((checkbox) => checkbox.checked).length;
    count.textContent = `${selectedCount} of ${checkboxes.length} selected`;
    selectAllButton.disabled = selectedCount === checkboxes.length;
    clearAllButton.disabled = selectedCount === 0;
  }

  async function updatePreview() {
    const selectedIds = checkboxes
      .filter((checkbox) => checkbox.checked)
      .map((checkbox) => Number(checkbox.value));
    const requestId = ++latestRequest;

    updateSelectionState();
    if (activeRequest) {
      activeRequest.abort();
      activeRequest = null;
    }

    if (selectedIds.length === 0) {
      preview.textContent = "";
      preview.setAttribute("aria-busy", "false");
      preview.hidden = true;
      emptyMessage.hidden = false;
      return;
    }

    emptyMessage.hidden = true;
    preview.hidden = false;
    preview.setAttribute("aria-busy", "true");
    preview.textContent = "Updating preview…";
    activeRequest = new AbortController();

    try {
      const response = await fetch(layout.dataset.previewUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ reference_ids: selectedIds }),
        signal: activeRequest.signal,
      });
      const result = await response.json();
      if (!response.ok) {
        throw new Error(result.error || "The preview could not be updated.");
      }
      if (requestId === latestRequest) {
        preview.textContent = result.bibtex;
      }
    } catch (error) {
      if (error.name === "AbortError" || requestId !== latestRequest) {
        return;
      }
      preview.textContent = `Preview unavailable: ${error.message}`;
    } finally {
      if (requestId === latestRequest) {
        preview.setAttribute("aria-busy", "false");
        activeRequest = null;
      }
    }
  }

  checkboxes.forEach((checkbox) => {
    checkbox.addEventListener("change", updatePreview);
  });

  selectAllButton.addEventListener("click", () => {
    checkboxes.forEach((checkbox) => {
      checkbox.checked = true;
    });
    updatePreview();
  });

  clearAllButton.addEventListener("click", () => {
    checkboxes.forEach((checkbox) => {
      checkbox.checked = false;
    });
    updatePreview();
  });

  if (previousPageButton && nextPageButton) {
    previousPageButton.addEventListener("click", () => {
      showPage(currentPage - 1);
    });

    nextPageButton.addEventListener("click", () => {
      showPage(currentPage + 1);
    });
  }

  form.addEventListener("submit", (event) => {
    if (checkboxes.some((checkbox) => checkbox.checked)) {
      return;
    }
    event.preventDefault();
    emptyMessage.hidden = false;
    emptyMessage.textContent = "Select at least one reference before downloading.";
  });

  showPage(1);
  updateSelectionState();
})();
