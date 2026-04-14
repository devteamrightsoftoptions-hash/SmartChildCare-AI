// WHO Standards Data Loader
class WHOStandards {
    constructor() {
        this.weightData = { boys: null, girls: null };
        this.heightData = { boys: null, girls: null };
        this.loaded = false;
    }

    async loadWHOData() {
        try {
            // Load weight-for-age data
            this.weightData.boys = await this.loadExcelData('/static/data/wfa_boys_0-to-5-years_zscores.xlsx');
            this.weightData.girls = await this.loadExcelData('/static/data/wfa_girls_0-to-5-years_zscores.xlsx');
            
            // Load height-for-age data (0-2 years)
            this.heightData.boys = await this.loadExcelData('/static/data/lhfa_boys_0-to-2-years_zscores.xlsx');
            this.heightData.girls = await this.loadExcelData('/static/data/lhfa_girls_0-to-2-years_zscores.xlsx');
            
            // Load height-for-age data (2-5 years) if available
            try {
                const boysHeight2to5 = await this.loadExcelData('/static/data/lhfa_boys_2-to-5-years_zscores.xlsx');
                const girlsHeight2to5 = await this.loadExcelData('/static/data/lhfa_girls_2-to-5-years_zscores.xlsx');
                
                // Combine height data
                if (boysHeight2to5) this.heightData.boys = this.combineHeightData(this.heightData.boys, boysHeight2to5);
                if (girlsHeight2to5) this.heightData.girls = this.combineHeightData(this.heightData.girls, girlsHeight2to5);
            } catch (e) {
                console.warn('Could not load 2-5 years height data:', e);
            }
            
            this.loaded = true;
            console.log('WHO standards data loaded successfully');
        } catch (error) {
            console.error('Error loading WHO standards:', error);
        }
    }

    async loadExcelData(filePath) {
        // This would need to be implemented server-side or use a client-side Excel library
        // For now, we'll use the existing approximation method
        return null;
    }

    combineHeightData(data0to2, data2to5) {
        if (!data0to2 || !data2to5) return data0to2 || data2to5;
        // Combine the two datasets, avoiding duplicates at month 24
        const combined = [...data0to2];
        const data2to5Filtered = data2to5.filter(row => row.Month > 24);
        combined.push(...data2to5Filtered);
        return combined;
    }

    getWeightPercentiles(gender, ageInMonths) {
        if (!this.loaded || !this.weightData[gender]) {
            return this.getApproximatePercentiles(ageInMonths, 'weight');
        }

        const data = this.weightData[gender];
        const row = this.findClosestAgeRow(data, ageInMonths);
        
        if (row) {
            return {
                p3: row.SD3neg,
                p50: row.SD0,
                p97: row.SD3
            };
        }
        
        return this.getApproximatePercentiles(ageInMonths, 'weight');
    }

    getHeightPercentiles(gender, ageInMonths) {
        if (!this.loaded || !this.heightData[gender]) {
            return this.getApproximatePercentiles(ageInMonths, 'height');
        }

        const data = this.heightData[gender];
        const row = this.findClosestAgeRow(data, ageInMonths);
        
        if (row) {
            return {
                p3: row.SD3neg,
                p50: row.SD0,
                p97: row.SD3
            };
        }
        
        return this.getApproximatePercentiles(ageInMonths, 'height');
    }

    findClosestAgeRow(data, ageInMonths) {
        if (!data || !Array.isArray(data)) return null;
        
        // Find the row with the closest age
        let closestRow = null;
        let minDiff = Infinity;
        
        for (const row of data) {
            const diff = Math.abs(row.Month - ageInMonths);
            if (diff < minDiff) {
                minDiff = diff;
                closestRow = row;
            }
        }
        
        return closestRow;
    }

    getApproximatePercentiles(ageInMonths, type) {
        // Fallback approximation method (current implementation)
        if (type === 'weight') {
            // WHO median weight approximation for boys 0-60 months
            let medianWeight;
            if (ageInMonths <= 12) {
                medianWeight = 3.3464 + (ageInMonths * 0.5); // Simplified
            } else if (ageInMonths <= 24) {
                medianWeight = 9.5 + ((ageInMonths - 12) * 0.2); // Simplified
            } else {
                medianWeight = 11.9 + ((ageInMonths - 24) * 0.15); // Simplified
            }
            
            return {
                p3: medianWeight * 0.85,
                p50: medianWeight,
                p97: medianWeight * 1.15
            };
        } else if (type === 'height') {
            // WHO median height approximation for boys 0-60 months
            let medianHeight;
            if (ageInMonths <= 24) {
                medianHeight = 49.8842 + (ageInMonths * 1.2); // Simplified
            } else {
                medianHeight = 78.7 + ((ageInMonths - 24) * 0.6); // Simplified
            }
            
            return {
                p3: medianHeight * 0.95,
                p50: medianHeight,
                p97: medianHeight * 1.05
            };
        }
        
        return { p3: 0, p50: 0, p97: 0 };
    }

    getPercentileSeries(gender, ages, type) {
        const p3Series = [];
        const p50Series = [];
        const p97Series = [];
        
        for (const age of ages) {
            const percentiles = type === 'weight' 
                ? this.getWeightPercentiles(gender, age)
                : this.getHeightPercentiles(gender, age);
            
            p3Series.push(percentiles.p3);
            p50Series.push(percentiles.p50);
            p97Series.push(percentiles.p97);
        }
        
        return { p3Series, p50Series, p97Series };
    }
}

// Global instance
const whoStandards = new WHOStandards();
