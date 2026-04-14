# Remove manual legends from all charts
with open('growth_list.html', 'r') as f:
    content = f.read()

# Remove height chart legend
content = content.replace(
    '            <div class="chart-legend">\n                <div class="legend-item">\n                    <div class="legend-color legend-child"></div>\n                    <span class="legend-label">Child\'s Height</span>\n                </div>\n                <div class="legend-item">\n                    <div class="legend-color legend-who"></div>\n                    <span class="legend-label">WHO Height Median</span>\n                </div>\n            </div>',
    ''
)

# Remove BMI chart legend
content = content.replace(
    '            <div class="chart-legend">\n                <div class="legend-item">\n                    <div class="legend-color legend-child"></div>\n                    <span class="legend-label">Child\'s BMI</span>\n                </div>\n                <div class="legend-item">\n                    <div class="legend-color legend-who"></div>\n                    <span class="legend-label">WHO BMI Median</span>\n                </div>\n            </div>',
    ''
)

with open('growth_list.html', 'w') as f:
    f.write(content)

print('Removed manual legends from all charts')
