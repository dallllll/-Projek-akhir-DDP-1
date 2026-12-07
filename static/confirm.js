(function () {
    const dialog = document.getElementById("confirmDialog");

    // Older browsers retain the original native confirmation fallback.
    if (!dialog || typeof dialog.showModal !== "function") return;

    const title = document.getElementById("confirmTitle");
    const message = document.getElementById("confirmMessage");
    const course = document.getElementById("confirmCourse");
    const cancel = document.getElementById("confirmCancel");
    const accept = document.getElementById("confirmAccept");
    if (!title || !message || !course || !cancel || !accept) return;

    let pending = null;
    const approved = new WeakSet();

    window.studyBuddyConfirm = function (event) {
        const form = event.currentTarget;

        if (approved.has(form)) return true;
        if (dialog.open) return false;
        if (typeof form.requestSubmit !== "function") {
            return window.confirm(form.dataset.confirmMessage);
        }

        title.textContent = form.dataset.confirmTitle;
        message.textContent = form.dataset.confirmMessage;
        course.textContent = form.dataset.confirmCourse || "";
        course.hidden = !course.textContent;
        accept.textContent = form.dataset.confirmLabel || "Lanjutkan";

        pending = { form, submitter: event.submitter };
        try {
            dialog.showModal();
            cancel.focus();
        } catch (error) {
            pending = null;
            return window.confirm(form.dataset.confirmMessage);
        }
        return false;
    };

    function cancelConfirmation() {
        pending = null;
        if (dialog.open) dialog.close();
    }

    cancel.addEventListener("click", cancelConfirmation);
    dialog.addEventListener("cancel", function (event) {
        event.preventDefault();
        cancelConfirmation();
    });

    accept.addEventListener("click", function () {
        if (!pending) return;
        const { form, submitter } = pending;
        pending = null;
        dialog.close();

        // Re-submit the exact original form, including its original CSRF token.
        approved.add(form);
        try {
            if (submitter) form.requestSubmit(submitter);
            else form.requestSubmit();
        } finally {
            approved.delete(form);
        }
    });
})();
