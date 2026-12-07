document.addEventListener("DOMContentLoaded", function () {

    const menuButton = document.getElementById("menuButton");
    const sidebar = document.getElementById("sidebar");

    if (!menuButton || !sidebar) {
        return;
    }

    function setMenu(open) {

        sidebar.classList.toggle("is-open", open);

        menuButton.setAttribute(
            "aria-expanded",
            String(open)
        );

        menuButton.setAttribute(
            "aria-label",
            open ? "Tutup navigasi" : "Buka navigasi"
        );

        menuButton.textContent = open ? "✕" : "☰";
    }

    menuButton.addEventListener("click", function () {

        const isOpen = sidebar.classList.contains("is-open");

        setMenu(!isOpen);
    });

    document.addEventListener("click", function (event) {

        if (
            !sidebar.contains(event.target) &&
            !menuButton.contains(event.target)
        ) {
            setMenu(false);
        }
    });

    document.addEventListener("keydown", function (event) {

        if (event.key === "Escape") {
            setMenu(false);
        }
    });

    sidebar.querySelectorAll("a").forEach(function (link) {

        link.addEventListener("click", function () {
            setMenu(false);
        });
    });

});