document.addEventListener('DOMContentLoaded', (event) => {

    // --- START: New Header Scroll Effect ---
    const header = document.querySelector('.navbar-header');
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            header.classList.add('scrolled');
        } else {
            header.classList.remove('scrolled');
        }
    });
    // --- END: New Header Scroll Effect ---

    // Main upload logic
    const uploadBtn = document.getElementById('uploadBtn');
    if (uploadBtn) {
        uploadBtn.addEventListener('click', () => {
            const fileInput = document.getElementById('csvFile');
            const file = fileInput.files[0];
            const statusDiv = document.getElementById('status');
            const resultsDiv = document.getElementById('results');

            if (!file) {
                statusDiv.innerHTML = `<div class="alert alert-warning">Please select a file first.</div>`;
                return;
            }

            statusDiv.innerHTML = `
                <div class="spinner-border text-primary" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                <span class="ms-2 text-light">Processing your file...</span>`;
            resultsDiv.classList.add('d-none');

            const formData = new FormData();
            formData.append('file', file);

            fetch('/upload', { method: 'POST', body: formData })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        statusDiv.innerHTML = `<div class="alert alert-success">File processed successfully!</div>`;
                        displayResults(data);
                        // Scroll to the results section smoothly
                        document.getElementById('results-section').scrollIntoView({ behavior: 'smooth' });
                    } else {
                        statusDiv.innerHTML = `<div class="alert alert-danger">Error: ${data.error}</div>`;
                    }
                })
                .catch(error => {
                    statusDiv.innerHTML = `<div class="alert alert-danger">An unexpected error occurred: ${error}</div>`;
                });
        });
    }

    // Function to display results
    function displayResults(data) {
        const resultsDiv = document.getElementById('results');
        const summaryDiv = document.getElementById('summary');
        const chartsDiv = document.getElementById('charts');
        const downloadBtn = document.getElementById('downloadReportBtn');
        const insightsList = document.getElementById('insightsList');

        summaryDiv.textContent = JSON.stringify(data.summary, null, 2);

        chartsDiv.innerHTML = '';
        data.charts.forEach(chartUrl => {
            const imgContainer = document.createElement('div');
            imgContainer.className = 'col-lg-6 mb-4';
            const img = document.createElement('img');
            img.src = chartUrl + '?t=' + new Date().getTime();
            img.className = 'img-fluid';
            img.style.borderRadius = '10px';
            img.style.border = '1px solid var(--border-color)';
            imgContainer.appendChild(img);
            chartsDiv.appendChild(imgContainer);
        });
        
        insightsList.innerHTML = '';
        if (data.insights && data.insights.length > 0) {
            data.insights.forEach(insightText => {
                const li = document.createElement('li');
                li.className = 'mb-2';
                li.innerHTML = `<i class="fa-solid fa-check-circle me-2" style="color: #10b981;"></i> ${insightText}`;
                insightsList.appendChild(li);
            });
        }
        
        downloadBtn.href = data.report_url;
        resultsDiv.classList.remove('d-none');
    }
});