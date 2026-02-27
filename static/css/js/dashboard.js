/* ================= DASHBOARD JAVASCRIPT ================= */

document.addEventListener("DOMContentLoaded", function () {

    console.log("Dashboard JS Loaded Successfully 🚀");

    // ================= SCORE CHART ENHANCEMENT =================
    const chartCanvas = document.getElementById("scoreChart");

    if (chartCanvas) {
        const scores = window.scores || [];
        const filenames = window.filenames || [];

        if (scores.length > 0 && filenames.length > 0) {

            const ctx = chartCanvas.getContext("2d");

            new Chart(ctx, {
                type: "bar",
                data: {
                    labels: filenames,
                    datasets: [{
                        label: "Resume Score (%)",
                        data: scores,
                        borderWidth: 2,
                        borderRadius: 6
                    }]
                },
                options: {
                    responsive: true,
                    animation: {
                        duration: 1200,
                        easing: "easeOutQuart"
                    },
                    plugins: {
                        legend: {
                            display: true,
                            labels: {
                                font: {
                                    size: 14
                                }
                            }
                        },
                        tooltip: {
                            callbacks: {
                                label: function(context) {
                                    return "Score: " + context.raw + "%";
                                }
                            }
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            max: 100,
                            ticks: {
                                stepSize: 10
                            }
                        }
                    }
                }
            });
        }
    }

    // ================= DELETE CONFIRMATION IMPROVEMENT =================
    const deleteButtons = document.querySelectorAll(".btn-danger");

    deleteButtons.forEach(button => {
        button.addEventListener("click", function (e) {
            const confirmDelete = confirm("Are you sure you want to delete this resume analysis?");
            if (!confirmDelete) {
                e.preventDefault();
            }
        });
    });

    // ================= HOVER EFFECT FOR TABLE ROWS =================
    const tableRows = document.querySelectorAll("table tbody tr");

    tableRows.forEach(row => {
        row.addEventListener("mouseenter", function () {
            row.style.transition = "all 0.2s ease";
            row.style.transform = "scale(1.01)";
        });

        row.addEventListener("mouseleave", function () {
            row.style.transform = "scale(1)";
        });
    });

    // ================= AUTO HIDE ALERTS =================
    const alerts = document.querySelectorAll(".alert");

    alerts.forEach(alert => {
        setTimeout(() => {
            alert.classList.remove("show");
            alert.classList.add("fade");
        }, 4000);
    });

});