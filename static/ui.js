document.addEventListener("DOMContentLoaded", function () {

    const root = document.documentElement;


    /* =========================
       THEME SWITCHER
    ========================= */

    let currentTheme = root.dataset.theme === "dark"
        ? "dark"
        : "light";

    const themeButton = document.createElement("button");

    themeButton.type = "button";

    themeButton.className = "theme-toggle";


    const sunIcon = `
        <svg viewBox="0 0 24 24"
             fill="none"
             stroke="currentColor"
             stroke-width="1.8"
             stroke-linecap="round"
             aria-hidden="true">

            <circle cx="12" cy="12" r="4"/>

            <path d="
                M12 2v2
                M12 20v2
                M2 12h2
                M20 12h2
                M4.93 4.93l1.42 1.42
                M17.65 17.65l1.42 1.42
                M4.93 19.07l1.42-1.42
                M17.65 6.35l1.42-1.42
            "/>

        </svg>
    `;


    const moonIcon = `
        <svg viewBox="0 0 24 24"
             fill="none"
             stroke="currentColor"
             stroke-width="1.8"
             stroke-linecap="round"
             stroke-linejoin="round"
             aria-hidden="true">

            <path d="
                M20.9 13.35
                A9 9 0 0 1 10.65 3.1
                A9 9 0 1 0 20.9 13.35
                Z
            "/>

        </svg>
    `;


    function updateThemeButton() {

        const isDark = currentTheme === "dark";

        themeButton.innerHTML = isDark
            ? sunIcon
            : moonIcon;

        themeButton.title = isDark
            ? "Aktifkan Light Mode"
            : "Aktifkan Dark Mode";

        themeButton.setAttribute(
            "aria-label",
            "Dark Mode"
        );

        themeButton.setAttribute(
            "aria-pressed",
            String(isDark)
        );
    }


    function setTheme(theme) {

        currentTheme = theme;

        root.dataset.theme = theme;

        try {

            localStorage.setItem(
                "studybuddy-theme",
                theme
            );

        } catch (error) {
            // Tema tetap dapat digunakan
        }

        updateThemeButton();
    }


    themeButton.addEventListener("click", function () {

        const nextTheme = currentTheme === "dark"
            ? "light"
            : "dark";

        setTheme(nextTheme);
    });


    const topbarRight = document.querySelector(
        ".topbar-right"
    );

    if (topbarRight) {

        topbarRight.prepend(themeButton);

    } else {

        themeButton.classList.add(
            "theme-toggle-floating"
        );

        document.body.appendChild(themeButton);
    }

    updateThemeButton();


    /* =========================
       RESPONSIVE SIDEBAR
    ========================= */

    const menuButton = document.getElementById(
        "menuButton"
    );

    const sidebar = document.getElementById(
        "sidebar"
    );

    if (!menuButton || !sidebar) {
        return;
    }


    function setMenu(open) {

        sidebar.classList.toggle(
            "is-open",
            open
        );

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

        const isOpen = sidebar.classList.contains(
            "is-open"
        );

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