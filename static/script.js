// DOM elements
const fileUploadArea = document.getElementById('fileUploadArea');
const cvFileInput = document.getElementById('cvFile');
const fileStatus = document.getElementById('fileStatus');
const urlList = document.getElementById('urlList');
const addUrlBtn = document.getElementById('addUrlBtn');
const startButton = document.getElementById('startButton');
const resultsSection = document.getElementById('resultsSection');
const resultsContent = document.getElementById('resultsContent');

// State
let uploadedFile = null;

// Initialize event listeners
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    checkFileStatus();
    updateRemoveButtons(); // Initialize remove button visibility
});

function initializeEventListeners() {
    // File upload area click
    fileUploadArea.addEventListener('click', () => {
        cvFileInput.click();
    });

    // File input change
    cvFileInput.addEventListener('change', handleFileSelect);

    // Drag and drop
    fileUploadArea.addEventListener('dragover', handleDragOver);
    fileUploadArea.addEventListener('dragleave', handleDragLeave);
    fileUploadArea.addEventListener('drop', handleDrop);

    // Form inputs
    urlList.addEventListener('input', validateForm);

    // Add URL button
    addUrlBtn.addEventListener('click', addUrl);

    // Start button
    startButton.addEventListener('click', startAgents);
}

function handleDragOver(e) {
    e.preventDefault();
    fileUploadArea.classList.add('dragover');
}

function handleDragLeave(e) {
    e.preventDefault();
    fileUploadArea.classList.remove('dragover');
}

function handleDrop(e) {
    e.preventDefault();
    fileUploadArea.classList.remove('dragover');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
}

function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        handleFile(file);
    }
}

function handleFile(file) {
    if (!file.type.includes('pdf')) {
        showFileStatus('Please select a PDF file', 'error');
        return;
    }

    uploadedFile = file;
    uploadFile(file);
}

async function uploadFile(file) {
    const formData = new FormData();
    formData.append('file', file);

    try {
        showFileStatus('Uploading file...', 'info');
        
        const response = await fetch('http://localhost:8000/upload', {
            method: 'POST',
            body: formData
          });

        // Check if response is ok first
        if (!response.ok) {
            const errorText = await response.text();
            console.error('Upload failed:', response.status, errorText);
            showFileStatus(`❌ Upload failed: Server error ${response.status}`, 'error');
            return;
        }

        // Try to parse as JSON
        let result;
        try {
            result = await response.json();
        } catch (jsonError) {
            console.error('JSON parse error:', jsonError);
            const responseText = await response.text();
            console.error('Response text:', responseText);
            showFileStatus(`❌ Upload failed: Invalid server response`, 'error');
            return;
        }

        showFileStatus(`✅ File uploaded: ${result.filename} (${formatFileSize(result.size)})`, 'success');
        validateForm();
    } catch (error) {
        console.error('Upload error:', error);
        showFileStatus(`❌ Upload error: ${error.message}`, 'error');
    }
}

function showFileStatus(message, type) {
    fileStatus.textContent = message;
    fileStatus.className = `file-status ${type}`;
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

async function checkFileStatus() {
    try {
        const response = await fetch('/status');
        const result = await response.json();
        
        if (result.file_uploaded) {
            showFileStatus(`✅ File ready: ${result.filename} (${formatFileSize(result.size)})`, 'success');
            validateForm();
        }
    } catch (error) {
        console.log('Could not check file status:', error);
    }
}

function addUrl() {
    const urlItem = document.createElement('div');
    urlItem.className = 'url-item';
    urlItem.innerHTML = `
        <input type="url" class="form-input url-input" placeholder="Enter job application URL">
        <button type="button" class="remove-url-btn" onclick="removeUrl(this)">×</button>
    `;
    urlList.appendChild(urlItem);
    updateRemoveButtons();
}

function removeUrl(button) {
    const urlItem = button.parentElement;
    urlList.removeChild(urlItem);
    updateRemoveButtons();
}

function updateRemoveButtons() {
    const urlItems = urlList.querySelectorAll('.url-item');
    urlItems.forEach((item, index) => {
        const removeBtn = item.querySelector('.remove-url-btn');
        if (urlItems.length === 1) {
            removeBtn.style.display = 'none';
        } else {
            removeBtn.style.display = 'flex';
        }
    });
}

function validateForm() {
    const hasFile = uploadedFile !== null;
    const urlInputs = urlList.querySelectorAll('.url-input');
    const hasValidUrls = Array.from(urlInputs).some(input => input.value.trim() !== '');
    
    startButton.disabled = !(hasFile && hasValidUrls);
}

async function startAgents() {
    if (startButton.disabled) return;

    // Get all URL values
    const urlInputs = urlList.querySelectorAll('.url-input');
    const jobUrls = Array.from(urlInputs)
        .map(input => input.value.trim())
        .filter(url => url !== '');

    if (jobUrls.length === 0) {
        showError('Please enter at least one job URL');
        return;
    }

    // Show loading state
    startButton.disabled = true;
    startButton.querySelector('.button-text').style.display = 'none';
    startButton.querySelector('.button-spinner').style.display = 'inline';

    // Hide previous results
    resultsSection.style.display = 'none';

    try {
        const formData = new FormData();
        formData.append('job_urls', JSON.stringify(jobUrls));

        const response = await fetch('http://localhost:8000/start', {
            method: 'POST',
            body: formData
        });
        

        const result = await response.json();

        if (response.ok) {
            showResults(result);
        } else {
            showError(result.error);
        }
    } catch (error) {
        showError(`Network error: ${error.message}`);
    } finally {
        // Reset button state
        startButton.disabled = false;
        startButton.querySelector('.button-text').style.display = 'inline';
        startButton.querySelector('.button-spinner').style.display = 'none';
    }
}

function showResults(result) {
    resultsContent.textContent = JSON.stringify(result, null, 2);
    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

function showError(errorMessage) {
    resultsContent.textContent = `Error: ${errorMessage}`;
    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}
