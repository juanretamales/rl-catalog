(function () {
    function readJsonScript(id, fallback) {
        const element = document.getElementById(id);
        if (!element) return fallback;

        try {
            return JSON.parse(element.textContent);
        } catch (error) {
            return fallback;
        }
    }

    const descriptionInitialValue = readJsonScript("datasource-description-initial", "");
    const contentInitialValue = readJsonScript("datasource-content-initial", "");

    const editorDescription = new toastui.Editor({
        el: document.querySelector("#editorDescription"),
        height: "520px",
        initialEditType: "wysiwyg",
        previewStyle: "vertical",
        initialValue: descriptionInitialValue,
    });

    const editorContent = new toastui.Editor({
        el: document.querySelector("#editorContent"),
        height: "700px",
        initialEditType: "wysiwyg",
        previewStyle: "vertical",
        initialValue: contentInitialValue,
    });

    let currentPreviewType = null;
    let panelDragging = false;

    function syncEditors() {
        document.getElementById("contentDescription").value = editorDescription.getMarkdown().trim();
        document.getElementById("contentContent").value = editorContent.getMarkdown().trim();
    }

    function stripHtml(html) {
        const temp = document.createElement("div");
        temp.innerHTML = html;
        return (temp.textContent || temp.innerText || "").trim();
    }

    function clearValidationErrors() {
        const errorBox = document.getElementById("formErrors");
        errorBox.classList.add("d-none");
        errorBox.innerHTML = "";

        document.getElementById("txtName").classList.remove("is-invalid");
        document.getElementById("typeSelect").classList.remove("is-invalid");
        document.getElementById("visibilitySelect").classList.remove("is-invalid");
    }

    function showValidationErrors(errors) {
        const errorBox = document.getElementById("formErrors");
        errorBox.innerHTML = `
            <strong>Corrige los siguientes campos:</strong>
            <ul class="mb-0 mt-2">
                ${errors.map((error) => `<li>${error}</li>`).join("")}
            </ul>
        `;
        errorBox.classList.remove("d-none");
        errorBox.scrollIntoView({ behavior: "smooth", block: "center" });
    }

    function validateForm() {
        clearValidationErrors();
        syncEditors();

        const errors = [];

        const nameInput = document.getElementById("txtName");
        const typeSelect = document.getElementById("typeSelect");
        const visibilitySelect = document.getElementById("visibilitySelect");

        const name = nameInput.value.trim();
        const typeValue = typeSelect.value.trim();
        const visibilityLevel = visibilitySelect.value.trim();

        const descriptionMd = document.getElementById("contentDescription").value.trim();
        const contentMd = document.getElementById("contentContent").value.trim();

        const descriptionText = stripHtml(editorDescription.getHTML());
        const contentText = stripHtml(editorContent.getHTML());

        if (!name) {
            errors.push("El nombre es obligatorio.");
            nameInput.classList.add("is-invalid");
        }

        if (!typeValue) {
            errors.push("Debes seleccionar un tipo de DataSource.");
            typeSelect.classList.add("is-invalid");
        }

        if (!visibilityLevel) {
            errors.push("Debes seleccionar un nivel de activo.");
            visibilitySelect.classList.add("is-invalid");
        }

        const hasDescription = descriptionMd.length > 0 && descriptionText.length > 0;
        const hasContent = contentMd.length > 0 && contentText.length > 0;

        if (!hasDescription && !hasContent) {
            errors.push("Debes ingresar al menos una descripcion o contenido.");
        }

        if (errors.length > 0) {
            showValidationErrors(errors);
            return false;
        }

        return true;
    }

    function validateAndSubmitForm(event) {
        const isValid = validateForm();
        if (!isValid) {
            event.preventDefault();
            return false;
        }
        return true;
    }

    function getPreviewHtml(type) {
        if (type === "description") {
            return editorDescription.getHTML();
        }
        return editorContent.getHTML();
    }

    function getPreviewTitle(type) {
        if (type === "description") {
            return "Vista previa - Descripcion";
        }
        return "Vista previa - Contenido";
    }

    function openPreview(type) {
        currentPreviewType = type;
        document.getElementById("previewPanelTitle").textContent = getPreviewTitle(type);
        document.getElementById("previewPanelContent").innerHTML = getPreviewHtml(type);
        document.getElementById("previewPanel").classList.add("open");
    }

    function closePreview() {
        document.getElementById("previewPanel").classList.remove("open");
        document.getElementById("previewPanel").removeAttribute("style");
    }

    function refreshCurrentPreview() {
        if (!currentPreviewType) return;
        document.getElementById("previewPanelContent").innerHTML = getPreviewHtml(currentPreviewType);
    }

    editorDescription.on("change", () => {
        if (currentPreviewType === "description") {
            refreshCurrentPreview();
        }
    });

    editorContent.on("change", () => {
        if (currentPreviewType === "content") {
            refreshCurrentPreview();
        }
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") {
            closePreview();
        }
    });

    document.getElementById("datasourceForm").addEventListener("submit", validateAndSubmitForm);

    document.querySelectorAll("[data-preview-type]").forEach((button) => {
        button.addEventListener("click", function () {
            openPreview(button.dataset.previewType);
        });
    });

    document.getElementById("closePreviewButton").addEventListener("click", closePreview);

    const insertModelCardBtn = document.getElementById("insertModelCardBtn");
    if (insertModelCardBtn) {
        insertModelCardBtn.addEventListener("click", function () {
            const template = readJsonScript("model-card-template-md", "");
            if (!template) return;

            const collapseEl = document.getElementById("collapseContent");
            if (collapseEl && window.bootstrap && window.bootstrap.Collapse) {
                window.bootstrap.Collapse.getOrCreateInstance(collapseEl, { toggle: false }).show();
            }

            const current = editorContent.getMarkdown().trim();
            editorContent.setMarkdown(current ? `${current}\n\n${template}` : template);
            if (currentPreviewType === "content") {
                refreshCurrentPreview();
            }
        });
    }

    (function enableDragPreviewPanel() {
        const panel = document.getElementById("previewPanel");
        const handle = document.getElementById("previewPanelHeader");

        let startX = 0;
        let startY = 0;
        let startLeft = 0;
        let startTop = 0;

        handle.addEventListener("mousedown", function (event) {
            if (window.innerWidth < 992) return;
            if (!panel.classList.contains("open")) return;

            panelDragging = true;
            panel.style.right = "auto";

            const rect = panel.getBoundingClientRect();
            panel.style.left = rect.left + "px";
            panel.style.top = rect.top + "px";

            startX = event.clientX;
            startY = event.clientY;
            startLeft = rect.left;
            startTop = rect.top;

            document.body.style.userSelect = "none";
        });

        document.addEventListener("mousemove", function (event) {
            if (!panelDragging) return;

            const nextLeft = startLeft + (event.clientX - startX);
            const nextTop = startTop + (event.clientY - startY);

            panel.style.left = Math.max(8, nextLeft) + "px";
            panel.style.top = Math.max(8, nextTop) + "px";
        });

        document.addEventListener("mouseup", function () {
            if (!panelDragging) return;
            panelDragging = false;
            document.body.style.userSelect = "";
        });
    })();

})();
