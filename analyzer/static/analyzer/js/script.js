/* =========================================
       DATA FROM DJANGO
    ========================================= */

    const fileTypeLabels = JSON.parse(
        document.getElementById("file-type-labels").textContent
    );

    const fileTypeValues = JSON.parse(
        document.getElementById("file-type-values").textContent
    );

    const monthLabels = JSON.parse(
        document.getElementById("month-labels").textContent
    );

    const monthValues = JSON.parse(
        document.getElementById("month-values").textContent
    );


    /* =========================================
       DOCUMENT TYPE DONUT CHART
    ========================================= */

    const fileTypeCanvas =
        document.getElementById("fileTypeChart");


    if (fileTypeCanvas) {

        new Chart(
            fileTypeCanvas,
            {

                type: "doughnut",

                data: {

                    labels: fileTypeLabels,

                    datasets: [

                        {

                            data: fileTypeValues,

                            backgroundColor: [

                                "#111318",

                                "#2E7D32",

                                "#F59E0B",

                                "#7C3AED",

                                "#E53935"

                            ],

                            borderColor: "#ffffff",

                            borderWidth: 3,

                            hoverOffset: 8

                        }

                    ]

                },

                options: {

                    responsive: true,

                    maintainAspectRatio: false,

                    cutout: "60%",

                    plugins: {

                        legend: {

                            position: "bottom",

                            labels: {

                                padding: 18,

                                usePointStyle: true,

                                pointStyle: "circle",

                                color: "#555b63",

                                font: {

                                    size: 12

                                }

                            }

                        },

                        tooltip: {

                            callbacks: {

                                label: function(context) {

                                    const value =
                                        context.raw;

                                    return (
                                        " "
                                        + context.label
                                        + ": "
                                        + value
                                    );

                                }

                            }

                        }

                    }

                }

            }
        );

    }


    /* =========================================
       ANALYSIS ACTIVITY LINE CHART
    ========================================= */

    const monthlyCanvas =
        document.getElementById("monthlyChart");


    if (monthlyCanvas) {

        new Chart(
            monthlyCanvas,
            {

                type: "line",

                data: {

                    labels: monthLabels,

                    datasets: [

                        {

                            label: "Analyses",

                            data: monthValues,

                            borderColor: "#2E7D32",

                            backgroundColor:
                                "rgba(46, 125, 50, 0.12)",

                            fill: true,

                            tension: 0.35,

                            borderWidth: 3,

                            pointRadius: 5,

                            pointHoverRadius: 7,

                            pointBackgroundColor:
                                "#2E7D32",

                            pointBorderColor:
                                "#ffffff",

                            pointBorderWidth: 2

                        }

                    ]

                },

                options: {

                    responsive: true,

                    maintainAspectRatio: false,

                    interaction: {

                        intersect: false,

                        mode: "index"

                    },

                    plugins: {

                        legend: {

                            display: false

                        },

                        tooltip: {

                            padding: 10,

                            displayColors: false,

                            callbacks: {

                                label: function(context) {

                                    return (
                                        " Analyses: "
                                        + context.parsed.y
                                    );

                                }

                            }

                        }

                    },

                    scales: {

                        x: {

                            grid: {

                                display: false

                            },

                            ticks: {

                                color: "#737b85"

                            }

                        },

                        y: {

                            beginAtZero: true,

                            ticks: {

                                precision: 0,

                                color: "#737b85"

                            },

                            grid: {

                                color: "#eeeeee"

                            }

                        }

                    }

                }

            }
        );

    }