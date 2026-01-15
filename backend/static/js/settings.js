document.addEventListener("DOMContentLoaded", () => {
    const email = document.getElementById("email_notifications");
    const market = document.getElementById("market_reports");
    const price = document.getElementById("price_alerts");
    const state = document.getElementById("default_state");
    const currency = document.getElementById("currency_format");
    const saveBtn = document.getElementById("save-btn");

    // Load settings
    fetch("/load_settings")
        .then(res => res.json())
        .then(data => {
            email.checked = data.email_notifications;
            market.checked = data.market_reports;
            price.checked = data.price_alerts;
            state.value = data.default_state;
            currency.value = data.currency_format;
        })
        .catch(err => console.error("Error loading settings:", err));

    // Save settings
    saveBtn.addEventListener("click", () => {
        const newSettings = {
            email_notifications: email.checked,
            market_reports: market.checked,
            price_alerts: price.checked,
            default_state: state.value,
            currency_format: currency.value
        };

        fetch("/save_settings", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(newSettings)
        })
        .then(res => res.json())
        .then(data => alert(data.message || "Settings saved!"))
        .catch(err => console.error("Error saving settings:", err));
    });
});
