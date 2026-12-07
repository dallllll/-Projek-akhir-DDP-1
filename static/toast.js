(function () {
    document.querySelectorAll(".toast-stack .toast").forEach(function (toast) {
        const closeButton = toast.querySelector(".toast-close");
        let timer;
        let dismissed = false;
        let hovered = false;
        let focused = false;

        function dismiss() {
            if (dismissed) return;
            dismissed = true;
            clearTimeout(timer);
            toast.classList.add("is-leaving");
            setTimeout(function () {
                const stack = toast.parentElement;
                toast.remove();
                if (stack && !stack.children.length) stack.remove();
            }, 200);
        }

        function resume() {
            clearTimeout(timer);
            if (!dismissed && !hovered && !focused) {
                timer = setTimeout(dismiss, 4000);
            }
        }

        closeButton.addEventListener("click", dismiss);
        toast.addEventListener("mouseenter", function () {
            hovered = true;
            resume();
        });
        toast.addEventListener("mouseleave", function () {
            hovered = false;
            resume();
        });
        toast.addEventListener("focusin", function () {
            focused = true;
            resume();
        });
        toast.addEventListener("focusout", function (event) {
            focused = toast.contains(event.relatedTarget);
            resume();
        });
        resume();
    });
})();
