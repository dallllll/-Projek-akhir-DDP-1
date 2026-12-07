// Smart Location: used by both Create and Edit.
(function () {
    const mode = document.getElementById("mode");
    const group = document.getElementById("offline-location");
    const location = document.getElementById("location");

    if (!mode || !group || !location) return;

    function updateLocation() {
        const offline = mode.value === "Offline";
        group.hidden = !offline;
        location.disabled = !offline;
        location.required = offline;
    }

    mode.addEventListener("change", updateLocation);
    updateLocation();
})();
