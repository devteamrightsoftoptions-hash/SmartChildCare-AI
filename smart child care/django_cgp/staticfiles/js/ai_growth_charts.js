// AI Growth Charts JavaScript
if (typeof ChartDataLabels !== 'undefined') {
    Chart.register(ChartDataLabels);
}
document.addEventListener('DOMContentLoaded', function () {
    try {
        // Get data from Django templates
        const growthRecords = JSON.parse(document.getElementById('growth-records-data').textContent);
        const aiChartData = JSON.parse(document.getElementById('ai-chart-data').textContent);
        const aiAnalysis = JSON.parse(document.getElementById('ai-analysis-data').textContent);
        const aiRecommendations = JSON.parse(document.getElementById('ai-recommendations-data').textContent);
        const heightRecommendations = JSON.parse(document.getElementById('height-recommendations-data').textContent);
        const weightRecommendations = JSON.parse(document.getElementById('weight-recommendations-data').textContent);

        // Update AI status
        updateAIStatus(aiAnalysis);

        // Initialize charts (no BMI chart)
        initializeCharts(growthRecords, aiChartData);

        // Display recommendations
        displayRecommendations(aiAnalysis, aiRecommendations, heightRecommendations, weightRecommendations);

    } catch (error) {
        console.error('Error initializing AI growth charts:', error);
        // Show error status
        const statusElement = document.getElementById('aiStatus');
        const statusText = document.getElementById('aiStatusText');
        if (statusElement && statusText) {
            statusElement.className = 'ai-status error';
            statusText.textContent = 'Error loading AI analysis - Please refresh the page';
        }
    }
});

function updateAIStatus(aiAnalysis) {
    const statusElement = document.getElementById('aiStatus');
    const statusText = document.getElementById('aiStatusText');

    if (aiAnalysis.error) {
        statusElement.className = 'ai-status error';
        statusText.textContent = 'AI Analysis Error: ' + aiAnalysis.error;
    } else if (aiAnalysis.summary) {
        statusElement.className = 'ai-status success';
        statusText.textContent = 'AI Analysis Complete - Comprehensive growth patterns analyzed';
    } else {
        statusElement.className = 'ai-status warning';
        statusText.textContent = 'Limited data for AI analysis - basic insights available';
    }
}

function initializeCharts(growthRecords, aiChartData) {
    if (aiChartData && aiChartData.dates) {
        // Weight Chart
        createWeightChart(aiChartData);

        // Height Chart  
        createHeightChart(aiChartData);

        // BMI Chart removed as requested
    } else {
        // Fallback to basic charts if AI data is not available
        createBasicCharts(growthRecords);
    }
}

function toFiniteNumber(value) {
    const numericValue = Number(value);
    return Number.isFinite(numericValue) ? numericValue : null;
}

function getSeriesValueAt(series, index) {
    if (!Array.isArray(series) || index < 0 || index >= series.length) {
        return null;
    }

    return toFiniteNumber(series[index]);
}

function getLastValidIndex(series) {
    if (!Array.isArray(series)) {
        return -1;
    }

    for (let index = series.length - 1; index >= 0; index -= 1) {
        if (getSeriesValueAt(series, index) !== null) {
            return index;
        }
    }

    return -1;
}

function getPreviousValidIndex(series, startIndex) {
    if (!Array.isArray(series)) {
        return -1;
    }

    for (let index = startIndex; index >= 0; index -= 1) {
        if (getSeriesValueAt(series, index) !== null) {
            return index;
        }
    }

    return -1;
}

function getUnitTolerance(unit) {
    return unit === 'kg' ? 0.25 : 0.8;
}

function getFallbackPercentileSeries(baseSeries, multiplier) {
    if (!Array.isArray(baseSeries)) {
        return [];
    }

    return baseSeries.map((value) => {
        const numericValue = toFiniteNumber(value);
        return numericValue === null ? null : numericValue * multiplier;
    });
}

function getLatestPercentileSnapshot(dates, childSeries, lowerSeries, medianSeries, upperSeries) {
    const latestIndex = getLastValidIndex(childSeries);
    if (latestIndex === -1) {
        return null;
    }

    const previousIndex = getPreviousValidIndex(childSeries, latestIndex - 1);

    return {
        index: latestIndex,
        previousIndex,
        dateLabel: formatChartDate(Array.isArray(dates) ? dates[latestIndex] : '', true),
        childValue: getSeriesValueAt(childSeries, latestIndex),
        lowerValue: getSeriesValueAt(lowerSeries, latestIndex),
        medianValue: getSeriesValueAt(medianSeries, latestIndex),
        upperValue: getSeriesValueAt(upperSeries, latestIndex),
        previousChildValue: getSeriesValueAt(childSeries, previousIndex),
        previousMedianValue: getSeriesValueAt(medianSeries, previousIndex)
    };
}

function getMetricZoneSummary(snapshot, metricLabel, unit) {
    const latestValueText = formatLineEndText(snapshot.childValue, unit);
    const intro = snapshot.dateLabel
        ? `Latest ${metricLabel} on ${snapshot.dateLabel} is ${latestValueText}.`
        : `Latest ${metricLabel} is ${latestValueText}.`;

    if (snapshot.lowerValue === null || snapshot.medianValue === null || snapshot.upperValue === null) {
        return `${intro} WHO percentile reference lines are not fully available for a detailed comparison yet.`;
    }

    const lowerText = formatLineEndText(snapshot.lowerValue, unit);
    const medianText = formatLineEndText(snapshot.medianValue, unit);
    const upperText = formatLineEndText(snapshot.upperValue, unit);
    const tolerance = getUnitTolerance(unit);

    if (snapshot.childValue < snapshot.lowerValue) {
        return `${intro} This is below the WHO 3rd percentile line (${lowerText}), so the point sits under the lower reference line for children of the same age.`;
    }

    if (snapshot.childValue > snapshot.upperValue) {
        return `${intro} This is above the WHO 97th percentile line (${upperText}), so the point sits above the upper reference line for children of the same age.`;
    }

    if (Math.abs(snapshot.childValue - snapshot.medianValue) <= tolerance) {
        return `${intro} This is very close to the WHO median line (${medianText}), which is the middle reference line for children of the same age.`;
    }

    if (snapshot.childValue < snapshot.medianValue) {
        return `${intro} This sits between the WHO 3rd percentile (${lowerText}) and the WHO median (${medianText}), so it is in the lower half of the usual reference range.`;
    }

    return `${intro} This sits between the WHO median (${medianText}) and the WHO 97th percentile (${upperText}), so it is in the upper half of the usual reference range.`;
}

function getPercentileGuideText(snapshot) {
    const withinReferenceBand = snapshot
        && snapshot.lowerValue !== null
        && snapshot.upperValue !== null
        && snapshot.childValue !== null
        && snapshot.childValue >= snapshot.lowerValue
        && snapshot.childValue <= snapshot.upperValue;

    if (withinReferenceBand) {
        return 'Percentile guide: the 50th percentile is the middle reference line, while the 3rd and 97th percentile lines are the lower and upper guide rails. Many healthy children grow anywhere inside that band.';
    }

    return `Percentile guide: the 50th percentile is the middle reference line, while the 3rd and 97th percentile lines are the lower and upper guide rails. A point outside that band is a sign to watch the pattern over time, not a diagnosis on its own.`;
}

function getTrendSummary(snapshot, metricLabel, unit) {
    if (!snapshot || snapshot.previousChildValue === null) {
        return `Trend summary: there is only one ${metricLabel} point to compare right now, so the next measurement will make it easier to see whether the child is following a steady percentile path.`;
    }

    const valueChange = snapshot.childValue - snapshot.previousChildValue;
    const absoluteChange = Math.abs(valueChange);
    const tolerance = getUnitTolerance(unit);
    const latestGapToMedian = snapshot.medianValue === null ? null : Math.abs(snapshot.childValue - snapshot.medianValue);
    const previousGapToMedian = snapshot.previousMedianValue === null ? null : Math.abs(snapshot.previousChildValue - snapshot.previousMedianValue);

    let changeText = `stayed almost the same`;
    if (absoluteChange > 0.05) {
        changeText = `${valueChange > 0 ? 'increased' : 'decreased'} by ${absoluteChange.toFixed(1)} ${unit}`;
    }

    let percentilePathText = 'is staying on a similar percentile path.';
    if (latestGapToMedian !== null && previousGapToMedian !== null) {
        if (latestGapToMedian < previousGapToMedian - tolerance) {
            percentilePathText = 'is moving closer to the WHO median line.';
        } else if (latestGapToMedian > previousGapToMedian + tolerance) {
            percentilePathText = 'is moving farther from the WHO median line.';
        }
    }

    return `Trend summary: compared with the previous record, ${metricLabel} ${changeText} and ${percentilePathText}`;
}

function buildPercentileSummary(metricLabel, unit, dates, childSeries, lowerSeries, medianSeries, upperSeries) {
    const snapshot = getLatestPercentileSnapshot(dates, childSeries, lowerSeries, medianSeries, upperSeries);

    if (!snapshot) {
        return [
            `No ${metricLabel} measurement is available yet for percentile comparison.`,
            'Percentile guide: the 3rd, 50th and 97th percentile lines are used to compare the child with WHO reference patterns for the same age.',
            `Add another ${metricLabel} record to see the child's trend more clearly over time.`
        ];
    }

    return [
        getMetricZoneSummary(snapshot, metricLabel, unit),
        getPercentileGuideText(snapshot),
        getTrendSummary(snapshot, metricLabel, unit)
    ];
}

function renderChartSummary(containerId, summaryPoints) {
    const container = document.getElementById(containerId);
    if (!container) {
        return;
    }

    container.innerHTML = summaryPoints
        .slice(0, 3)
        .map((point, index) => (
            `<li class="chart-summary-item"><span class="chart-summary-number">${index + 1}</span><span class="chart-summary-text">${point}</span></li>`
        ))
        .join('');
}

function renderGrowthSummaries(aiChartData) {
    const dates = Array.isArray(aiChartData.dates) ? aiChartData.dates : [];
    const weightMedianSeries = Array.isArray(aiChartData.who_weights) ? aiChartData.who_weights : [];
    const heightMedianSeries = Array.isArray(aiChartData.who_heights) ? aiChartData.who_heights : [];
    const weightLowerSeries = Array.isArray(aiChartData.who_weights_3rd) && aiChartData.who_weights_3rd.length
        ? aiChartData.who_weights_3rd
        : getFallbackPercentileSeries(weightMedianSeries, 0.85);
    const weightUpperSeries = Array.isArray(aiChartData.who_weights_97th) && aiChartData.who_weights_97th.length
        ? aiChartData.who_weights_97th
        : getFallbackPercentileSeries(weightMedianSeries, 1.15);
    const heightLowerSeries = Array.isArray(aiChartData.who_heights_3rd) && aiChartData.who_heights_3rd.length
        ? aiChartData.who_heights_3rd
        : getFallbackPercentileSeries(heightMedianSeries, 0.95);
    const heightUpperSeries = Array.isArray(aiChartData.who_heights_97th) && aiChartData.who_heights_97th.length
        ? aiChartData.who_heights_97th
        : getFallbackPercentileSeries(heightMedianSeries, 1.05);

    renderChartSummary(
        'weightChartSummary',
        buildPercentileSummary('weight', 'kg', dates, aiChartData.weights, weightLowerSeries, weightMedianSeries, weightUpperSeries)
    );

    renderChartSummary(
        'heightChartSummary',
        buildPercentileSummary('height', 'cm', dates, aiChartData.heights, heightLowerSeries, heightMedianSeries, heightUpperSeries)
    );
}

function renderUnavailableGrowthSummaries(growthRecords) {
    const latestRecord = Array.isArray(growthRecords) && growthRecords.length ? growthRecords[growthRecords.length - 1] : null;
    const latestWeightValue = latestRecord ? toFiniteNumber(latestRecord.weight) : null;
    const latestHeightValue = latestRecord ? toFiniteNumber(latestRecord.height) : null;
    const latestWeight = latestWeightValue !== null
        ? `${latestWeightValue.toFixed(1)} kg`
        : 'not available yet';
    const latestHeight = latestHeightValue !== null
        ? `${latestHeightValue.toFixed(1)} cm`
        : 'not available yet';

    renderChartSummary('weightChartSummary', [
        `Latest weight is ${latestWeight}.`,
        'WHO percentile comparison could not be loaded for the weight chart right now.',
        'Refresh the page after the chart data loads to see a simple three-point percentile explanation.'
    ]);

    renderChartSummary('heightChartSummary', [
        `Latest height is ${latestHeight}.`,
        'WHO percentile comparison could not be loaded for the height chart right now.',
        'Refresh the page after the chart data loads to see a simple three-point percentile explanation.'
    ]);
}

function formatChartDate(label, includeYear = false) {
    if (!label) {
        return '';
    }

    const normalizedLabel = /^\d{4}-\d{2}-\d{2}$/.test(label) ? `${label}T00:00:00` : label;
    const parsedDate = new Date(normalizedLabel);

    if (Number.isNaN(parsedDate.getTime())) {
        return label;
    }

    const formatOptions = includeYear
        ? { day: 'numeric', month: 'short', year: 'numeric' }
        : { day: 'numeric', month: 'short' };

    return new Intl.DateTimeFormat(undefined, formatOptions).format(parsedDate);
}

function getDatasetLabelColor(dataset) {
    if (Array.isArray(dataset.borderColor)) {
        return dataset.borderColor[0] || '#334155';
    }

    return dataset.borderColor || '#334155';
}

function drawRoundedRect(ctx, x, y, width, height, radius) {
    const safeRadius = Math.min(radius, width / 2, height / 2);

    ctx.beginPath();
    ctx.moveTo(x + safeRadius, y);
    ctx.lineTo(x + width - safeRadius, y);
    ctx.quadraticCurveTo(x + width, y, x + width, y + safeRadius);
    ctx.lineTo(x + width, y + height - safeRadius);
    ctx.quadraticCurveTo(x + width, y + height, x + width - safeRadius, y + height);
    ctx.lineTo(x + safeRadius, y + height);
    ctx.quadraticCurveTo(x, y + height, x, y + height - safeRadius);
    ctx.lineTo(x, y + safeRadius);
    ctx.quadraticCurveTo(x, y, x + safeRadius, y);
    ctx.closePath();
}

function formatLineEndText(value, unit) {
    if (value === null || value === undefined || Number.isNaN(value)) {
        return unit ? `0.0 ${unit}` : '0.0';
    }

    const formattedValue = Number(value).toFixed(1);
    return `${formattedValue}${unit ? ` ${unit}` : ''}`;
}

const chartLineLabelPlugin = {
    id: 'lineEndLabels',
    afterDatasetsDraw(chart, args, pluginOptions) {
        if (!pluginOptions || pluginOptions.display === false) {
            return;
        }

        const { ctx, chartArea, data } = chart;
        if (!chartArea) {
            return;
        }

        const labels = data.datasets
            .map((dataset, datasetIndex) => {
                const meta = chart.getDatasetMeta(datasetIndex);
                if (meta.hidden || !meta.data || !meta.data.length) {
                    return null;
                }

                for (let pointIndex = meta.data.length - 1; pointIndex >= 0; pointIndex -= 1) {
                    const rawValue = dataset.data[pointIndex];
                    const point = meta.data[pointIndex];
                    if (rawValue === null || rawValue === undefined || Number.isNaN(rawValue) || !point) {
                        continue;
                    }

                    const label = dataset.endLabel && dataset.endLabel !== dataset.label
                        ? dataset.endLabel
                        : formatLineEndText(rawValue, pluginOptions.valueUnit);
                    return {
                        text: label,
                        color: getDatasetLabelColor(dataset),
                        pointX: point.x,
                        pointY: point.y,
                        targetY: point.y
                    };
                }

                return null;
            })
            .filter(Boolean)
            .sort((left, right) => left.targetY - right.targetY);

        if (!labels.length) {
            return;
        }

        const labelHeight = pluginOptions.labelHeight || 24;
        const labelPaddingX = pluginOptions.labelPaddingX || 10;
        const minGap = pluginOptions.minGap || 26;
        const labelX = chartArea.right + (pluginOptions.offsetX || 14);
        const minY = chartArea.top + labelHeight / 2;
        const maxY = chartArea.bottom - labelHeight / 2;

        labels.forEach((label, index) => {
            const previousY = index > 0 ? labels[index - 1].targetY : minY;
            label.targetY = Math.max(label.targetY, index > 0 ? previousY + minGap : minY);
        });

        for (let index = labels.length - 1; index >= 0; index -= 1) {
            const nextY = index < labels.length - 1 ? labels[index + 1].targetY : maxY;
            labels[index].targetY = Math.min(labels[index].targetY, index < labels.length - 1 ? nextY - minGap : maxY);
        }

        ctx.save();
        ctx.font = pluginOptions.font || '600 12px Inter, sans-serif';
        ctx.textBaseline = 'middle';

        labels.forEach((label) => {
            const textWidth = ctx.measureText(label.text).width;
            const boxWidth = textWidth + (labelPaddingX * 2);
            const boxHeight = labelHeight;
            const boxY = label.targetY - (boxHeight / 2);
            const connectorStartX = Math.min(label.pointX + 8, labelX - 16);
            const connectorEndX = labelX - 8;

            ctx.strokeStyle = label.color;
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.moveTo(connectorStartX, label.pointY);
            ctx.lineTo(connectorEndX, label.targetY);
            ctx.stroke();

            ctx.fillStyle = 'rgba(255, 255, 255, 0.96)';
            ctx.strokeStyle = label.color;
            ctx.lineWidth = 1.5;
            drawRoundedRect(ctx, labelX, boxY, boxWidth, boxHeight, 12);
            ctx.fill();
            ctx.stroke();

            ctx.fillStyle = label.color;
            ctx.fillText(label.text, labelX + labelPaddingX, label.targetY);
        });

        ctx.restore();
    }
};

function buildChartOptions(yAxisTitle, unit) {
    const compactLineLabels = window.innerWidth < 768;

    return {
        responsive: true,
        maintainAspectRatio: false,
        layout: {
            padding: {
                top: 32,
                right: compactLineLabels ? 112 : 160,
                bottom: 4,
                left: 4
            }
        },
        plugins: {
            title: {
                display: false
            },
            legend: {
                display: false
            },
            tooltip: {
                mode: 'index',
                intersect: false,
                padding: 12,
                backgroundColor: 'rgba(255, 255, 255, 0.96)',
                titleColor: '#0f172a',
                bodyColor: '#1e293b',
                borderColor: 'rgba(148, 163, 184, 0.3)',
                borderWidth: 1,
                callbacks: {
                    title: function (items) {
                        return formatChartDate(items[0] && items[0].label, true);
                    },
                    label: function (context) {
                        const value = context.parsed.y;
                        return context.dataset.label + ': ' + (value !== null && value !== undefined ? value.toFixed(1) + ' ' + unit : 'N/A');
                    }
                }
            },
            lineEndLabels: {
                display: true,
                offsetX: 14,
                minGap: 28,
                labelHeight: 24,
                labelPaddingX: 10,
                valueUnit: unit,
                compact: compactLineLabels
            },
            datalabels: {
                display: false // Default to false, will override for specific datasets
            }
        },
        scales: {
            y: {
                beginAtZero: false,
                title: {
                    display: true,
                    text: yAxisTitle,
                    color: '#334155',
                    font: {
                        size: 12,
                        weight: '600'
                    }
                },
                ticks: {
                    color: '#64748b',
                    padding: 8
                },
                grid: {
                    color: 'rgba(148, 163, 184, 0.18)',
                    drawBorder: false
                }
            },
            x: {
                title: {
                    display: true,
                    text: 'Measurement Date',
                    color: '#334155',
                    font: {
                        size: 12,
                        weight: '600'
                    }
                },
                ticks: {
                    color: '#64748b',
                    autoSkip: true,
                    maxTicksLimit: 6,
                    maxRotation: 0,
                    minRotation: 0,
                    padding: 10,
                    callback: function (value) {
                        return formatChartDate(this.getLabelForValue(value));
                    }
                },
                grid: {
                    display: false,
                    drawBorder: false
                }
            }
        },
        interaction: {
            mode: 'nearest',
            axis: 'x',
            intersect: false
        }
    };
}

function createWeightChart(aiChartData) {
    const ctx = document.getElementById('weightChart').getContext('2d');

    // Ensure predicted weights data exists and has valid values
    const hasPredictions = aiChartData.predicted_weights &&
        aiChartData.predicted_weights.some(val => val !== null && val !== undefined);

    // Calculate accurate WHO percentiles if possible
    const whoP3 = aiChartData.who_weights_3rd || aiChartData.who_weights.map(w => w * 0.85);
    const whoP97 = aiChartData.who_weights_97th || aiChartData.who_weights.map(w => w * 1.15);

    new Chart(ctx, {
        type: 'line',
        plugins: [chartLineLabelPlugin, ChartDataLabels],
        data: {
            labels: aiChartData.dates,
            datasets: [
                {
                    label: "Child's Data",
                    endLabel: "Child's Data",
                    data: aiChartData.weights,
                    borderColor: '#667eea',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 5,
                    pointBackgroundColor: '#667eea',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                    datalabels: {
                        display: true,
                        align: 'top',
                        anchor: 'end',
                        backgroundColor: '#667eea',
                        color: '#fff',
                        borderRadius: 4,
                        font: {
                            weight: 'bold',
                            size: 11
                        },
                        padding: 4,
                        formatter: function(value) {
                            return value ? value.toFixed(1) : '';
                        }
                    }
                },
                {
                    label: 'WHO 3rd Percentile',
                    endLabel: 'WHO 3rd Percentile',
                    data: whoP3,
                    borderColor: 'rgba(239, 68, 68, 0.6)',
                    backgroundColor: 'rgba(239, 68, 68, 0.05)',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    fill: false,
                    tension: 0.3,
                    pointRadius: 0
                },
                {
                    label: 'WHO 97th Percentile',
                    endLabel: 'WHO 97th Percentile',
                    data: whoP97,
                    borderColor: 'rgba(245, 158, 11, 0.6)',
                    backgroundColor: 'rgba(245, 158, 11, 0.05)',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    fill: false,
                    tension: 0.3,
                    pointRadius: 0
                },
                {
                    label: 'WHO Median (50th %)',
                    endLabel: 'WHO Median (50th %)',
                    data: aiChartData.who_weights,
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    borderWidth: 3,
                    borderDash: [10, 5],
                    fill: false,
                    tension: 0.3,
                    pointRadius: 3,
                    pointBackgroundColor: '#10b981'
                }
            ]
        },
        options: buildChartOptions('Weight (kg)', 'kg')
    });
}

function createHeightChart(aiChartData) {
    const ctx = document.getElementById('heightChart').getContext('2d');

    // Ensure predicted heights data exists and has valid values
    const hasPredictions = aiChartData.predicted_heights &&
        aiChartData.predicted_heights.some(val => val !== null && val !== undefined);

    // Calculate accurate WHO percentiles if possible
    const whoP3 = aiChartData.who_heights_3rd || aiChartData.who_heights.map(h => h * 0.95);
    const whoP97 = aiChartData.who_heights_97th || aiChartData.who_heights.map(h => h * 1.05);

    new Chart(ctx, {
        type: 'line',
        plugins: [chartLineLabelPlugin, ChartDataLabels],
        data: {
            labels: aiChartData.dates,
            datasets: [
                {
                    label: "Child's Data",
                    endLabel: "Child's Data",
                    data: aiChartData.heights,
                    borderColor: '#3b82f6',
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 5,
                    pointBackgroundColor: '#3b82f6',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                    datalabels: {
                        display: true,
                        align: 'top',
                        anchor: 'end',
                        backgroundColor: '#3b82f6',
                        color: '#fff',
                        borderRadius: 4,
                        font: {
                            weight: 'bold',
                            size: 11
                        },
                        padding: 4,
                        formatter: function(value) {
                            return value ? value.toFixed(1) : '';
                        }
                    }
                },
                {
                    label: 'WHO 3rd Percentile',
                    endLabel: 'WHO 3rd Percentile',
                    data: whoP3,
                    borderColor: 'rgba(239, 68, 68, 0.6)',
                    backgroundColor: 'rgba(239, 68, 68, 0.05)',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    fill: false,
                    tension: 0.3,
                    pointRadius: 0
                },
                {
                    label: 'WHO 97th Percentile',
                    endLabel: 'WHO 97th Percentile',
                    data: whoP97,
                    borderColor: 'rgba(245, 158, 11, 0.6)',
                    backgroundColor: 'rgba(245, 158, 11, 0.05)',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    fill: false,
                    tension: 0.3,
                    pointRadius: 0
                },
                {
                    label: 'WHO Median (50th %)',
                    endLabel: 'WHO Median (50th %)',
                    data: aiChartData.who_heights,
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    borderWidth: 3,
                    borderDash: [10, 5],
                    fill: false,
                    tension: 0.3,
                    pointRadius: 3,
                    pointBackgroundColor: '#10b981'
                }
            ]
        },
        options: buildChartOptions('Height (cm)', 'cm')
    });
}

function createBMIChart(growthRecords, aiChartData) {
    const ctx = document.getElementById('bmiChart').getContext('2d');

    // Calculate BMI values
    const bmiValues = growthRecords.map(record => {
        const heightInMeters = record.height / 100;
        return record.weight / (heightInMeters * heightInMeters);
    });

    // Calculate WHO BMI medians (simplified calculation)
    const whoBMIValues = aiChartData.who_weights.map((weight, index) => {
        const heightInMeters = aiChartData.who_heights[index] / 100;
        return weight / (heightInMeters * heightInMeters);
    });

    new Chart(ctx, {
        type: 'line',
        data: {
            labels: aiChartData.dates,
            datasets: [
                {
                    label: "Child's BMI",
                    data: bmiValues,
                    borderColor: '#f59e0b',
                    backgroundColor: 'rgba(245, 158, 11, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4
                },
                {
                    label: 'WHO Median BMI',
                    data: whoBMIValues,
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    fill: false,
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'BMI Progress vs WHO Standards',
                    font: { size: 16, weight: 'bold' }
                },
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    callbacks: {
                        label: function (context) {
                            return context.dataset.label + ': ' + context.parsed.y.toFixed(1) + ' kg/mÂ²';
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: false,
                    title: {
                        display: true,
                        text: 'BMI (kg/mÂ²)'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Date'
                    }
                }
            },
            interaction: {
                mode: 'nearest',
                axis: 'x',
                intersect: false
            }
        }
    });
}

function createBasicCharts(growthRecords) {
    // Fallback basic chart implementation
    console.log('Creating basic charts with limited data');

    // Simple weight chart
    const weightCtx = document.getElementById('weightChart').getContext('2d');
    const weightData = growthRecords.map(record => record.weight);
    const dates = growthRecords.map(record => record.record_date);

    new Chart(weightCtx, {
        type: 'line',
        plugins: [ChartDataLabels],
        data: {
            labels: dates,
            datasets: [{
                label: 'Weight (kg)',
                data: weightData,
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                borderWidth: 2,
                fill: true,
                datalabels: {
                    display: true,
                    align: 'top',
                    anchor: 'end',
                    backgroundColor: '#667eea',
                    color: '#fff',
                    borderRadius: 4,
                    padding: 4,
                    formatter: function(value) {
                        return value ? value.toFixed(1) : '';
                    }
                }
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Weight Progress'
                }
            }
        }
    });
}

function displayRecommendations(aiAnalysis, aiRecommendations, heightRecommendations, weightRecommendations) {
    // Weight recommendations
    const weightRecs = document.getElementById('weightRecommendations');
    if (weightRecs && weightRecommendations && weightRecommendations.length > 0) {
        const categoryLabel = weightRecommendations[0].title || "WEIGHT STATUS";

        let weightHTML = `
            <div style="font-size: 1.25rem; font-weight: 800; color: #059669; margin-bottom: 15px; text-transform: uppercase; border-bottom: 2px solid #f1f5f9; padding-bottom: 8px;">
                ${categoryLabel}
            </div>
            <ul class="recommendation-list">`;

        weightRecommendations.forEach((rec) => {
            const content = typeof rec === 'object' ? rec.action : rec;
            weightHTML += `<li><i class="fas fa-check" style="font-size: 0.7rem; color: #10b981; margin-top: 6px;"></i><div>${content}</div></li>`;
        });

        weightHTML += '</ul>';
        weightRecs.innerHTML = weightHTML;
    }

    // Height recommendations
    const heightRecs = document.getElementById('heightRecommendations');
    if (heightRecs && heightRecommendations && heightRecommendations.length > 0) {
        const categoryLabel = heightRecommendations[0].title || "HEIGHT STATUS";

        let heightHTML = `
            <div style="font-size: 1.25rem; font-weight: 800; color: #1d4ed8; margin-bottom: 15px; text-transform: uppercase; border-bottom: 2px solid #f1f5f9; padding-bottom: 8px;">
                ${categoryLabel}
            </div>
            <ul class="recommendation-list">`;

        heightRecommendations.forEach((rec) => {
            const content = typeof rec === 'object' ? rec.action : rec;
            heightHTML += `<li><i class="fas fa-check" style="font-size: 0.7rem; color: #3b82f6; margin-top: 6px;"></i><div>${content}</div></li>`;
        });

        heightHTML += '</ul>';
        heightRecs.innerHTML = heightHTML;
    }
}

