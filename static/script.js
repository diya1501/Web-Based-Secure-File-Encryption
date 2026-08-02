document.addEventListener('DOMContentLoaded', () => {
    const fileInput = document.getElementById('file-input');
    let selectedFiles = [];

    // ==================== TAB SWITCHING ====================
    function showTab(tabName) {
        document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
        document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
        document.getElementById(`${tabName}-tab`).classList.add('active');
        event.target.classList.add('active');

        // Hide results and errors when switching tabs
        document.getElementById('encrypt-result').style.display = 'none';
        document.getElementById('decrypt-result').style.display = 'none';
        document.getElementById('encrypt-error').style.display = 'none';
        document.getElementById('decrypt-error').style.display = 'none';
    }
    window.showTab = showTab; // ✅ make accessible to HTML buttons

    // ==================== FILE INPUT DISPLAY ====================
    fileInput.addEventListener('change', function (e) {
        const newFiles = Array.from(e.target.files);
        selectedFiles = [...selectedFiles, ...newFiles]; // merge with previous

        // remove duplicates
        selectedFiles = selectedFiles.filter((file, index, self) =>
            index === self.findIndex(f => f.name === file.name)
        );

        // update display
        if (selectedFiles.length > 0) {
            document.getElementById('file-name').textContent =
                selectedFiles.map(f => f.name).join(', ');
        } else {
            document.getElementById('file-name').textContent = 'No file chosen';
        }

        // reset input so same file can be reselected
        fileInput.value = '';
    });

    // ==================== DECRYPT FILE DISPLAY ====================
    document.getElementById('encrypted-file-input').addEventListener('change', function (e) {
        const fileName = e.target.files[0]?.name || 'No file chosen';
        document.getElementById('encrypted-file-name').textContent = fileName;
    });

    document.getElementById('key-file-input').addEventListener('change', function (e) {
        const fileName = e.target.files[0]?.name || 'No file chosen';
        document.getElementById('key-file-name').textContent = fileName;
    });

    // ==================== ENCRYPT FORM SUBMISSION ====================
    document.getElementById('encrypt-form').addEventListener('submit', async function (e) {
        e.preventDefault();
        console.log("Selected files before encrypt:", selectedFiles);

        const files = selectedFiles;
        if (!files || files.length === 0) {
            alert("Please select at least one file to encrypt.");
            return;
        }

        const algorithm = document.querySelector('input[name="algorithm"]:checked').value;
        const loader = document.getElementById('loader');
        const resultsDiv = document.getElementById('encrypt-result');
        const errorDiv = document.getElementById('encrypt-error');
        const progressContainer = document.getElementById('progress-container');
        const progressBar = document.getElementById('upload-progress');
        const progressText = document.getElementById('progress-text');

        // reset UI
        loader.style.display = 'flex';
        errorDiv.style.display = 'none';
        resultsDiv.style.display = 'none';
        resultsDiv.innerHTML = '';
        progressContainer.style.display = 'block';
        progressBar.value = 0;
        progressText.textContent = '0%';

        let processed = 0;

        for (let file of files) {
            const formData = new FormData();
            formData.append('file', file);
            formData.append('algorithm', algorithm);

            try {
                // upload + progress tracking
                await new Promise((resolve, reject) => {
                    const xhr = new XMLHttpRequest();
                    xhr.upload.onprogress = (e) => {
                        if (e.lengthComputable) {
                            const percent = ((processed + e.loaded / e.total) / files.length) * 100;
                            progressBar.value = percent;
                            progressText.textContent = `${percent.toFixed(1)}%`;
                        }
                    };
                    xhr.onload = () => {
                        if (xhr.status === 200) {
                            const data = JSON.parse(xhr.responseText);
                            if (data.success) {
                                resultsDiv.innerHTML += `
                                    <div class="file-result">
                                        <p><strong>${file.name}</strong> encrypted with ${data.algorithm}</p>
                                        <a href="/download/${data.encrypted_file}" class="btn-download" download>📥 Download Encrypted</a>
                                        <a href="/download-key/${data.key_file}" class="btn-download" download>🔑 Download Key</a>
                                        <hr>
                                    </div>
                                `;
                                resolve();
                            } else {
                                resultsDiv.innerHTML += `<p>❌ ${file.name}: ${data.error}</p>`;
                                resolve();
                            }
                        } else {
                            reject(new Error(`Upload failed for ${file.name}`));
                        }
                    };
                    xhr.onerror = () => reject(new Error(`Network error for ${file.name}`));
                    xhr.open('POST', '/encrypt');
                    xhr.send(formData);
                });
            } catch (error) {
                resultsDiv.innerHTML += `<p>❌ ${file.name}: ${error.message}</p>`;
            }

            processed++;
        }

        loader.style.display = 'none';
        progressContainer.style.display = 'none';
        resultsDiv.style.display = 'block';
    });

    // ==================== DECRYPT FORM SUBMISSION ====================
    document.getElementById('decrypt-form').addEventListener('submit', async function (e) {
        e.preventDefault();

        const formData = new FormData(this);
        const loader = document.getElementById('loader');
        const resultDiv = document.getElementById('decrypt-result');
        const errorDiv = document.getElementById('decrypt-error');

        resultDiv.style.display = 'none';
        errorDiv.style.display = 'none';
        loader.style.display = 'flex';

        try {
            const response = await fetch('/decrypt', {
                method: 'POST',
                body: formData
            });
            const data = await response.json();

            if (data.success) {
                document.getElementById('dec-algorithm').textContent = data.algorithm;
                document.getElementById('download-decrypted').href = `/download/${data.decrypted_file}`;
                resultDiv.style.display = 'block';
                this.reset();
                document.getElementById('encrypted-file-name').textContent = 'No file chosen';
                document.getElementById('key-file-name').textContent = 'No file chosen';
            } else {
                throw new Error(data.error || 'Decryption failed');
            }
        } catch (error) {
            errorDiv.textContent = 'Error: ' + error.message;
            errorDiv.style.display = 'block';
        } finally {
            loader.style.display = 'none';
        }
    });
});
