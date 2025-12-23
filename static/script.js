document.addEventListener('DOMContentLoaded', () => {
    // Get references to all necessary DOM elements
    const uploadInput = document.getElementById('image-upload-input');
    const uploadArea = document.getElementById('upload-area');
    const scannerContainer = document.getElementById('scanner-container');
    const resultsContainer = document.getElementById('results-container');

    // Listen for a file to be selected
    uploadInput.addEventListener('change', (event) => {
        const file = event.target.files[0];
        if (file) {
            handleImageUpload(file);
        }
    });

    /**
     * Handles the process of reading the file and sending it to the backend.
     * @param {File} file The image file selected by the user.
     */
    const handleImageUpload = (file) => {
        const reader = new FileReader();

        // Read the file as a Data URL (which is Base64 encoded)
        reader.readAsDataURL(file);

        // When the reader is done, this function will execute
        reader.onload = async () => {
            // The result includes the mime type and encoding, e.g., "data:image/jpeg;base64,"
            // We only need the part after the comma.
            const base64Image = reader.result.split(',')[1];
            
            // Prepare the UI for the API call
            prepareUIForAnalysis();

            try {
                // Send the image data to the backend API
                const results = await analyzeImageWithAI(base64Image);
                // If successful, display the results
                displayResults(results);
            } catch (error) {
                // If there's an error, display it
                displayError(error);
            } finally {
                // Always hide the scanner when done
                scannerContainer.classList.add('hidden');
            }
        };

        // Handle potential errors during file reading
        reader.onerror = (error) => {
            console.error('Error reading file:', error);
            displayError({ message: 'There was an error reading the selected file.' });
        };
    };

    /**
     * Prepares the UI for the analysis, showing the scanner and clearing old results.
     */
    const prepareUIForAnalysis = () => {
        // Clear previous results
        resultsContainer.innerHTML = '';
        resultsContainer.classList.remove('visible');
        
        // Hide the upload area and show the scanner
        uploadArea.classList.add('hidden');
        scannerContainer.classList.remove('hidden');
    };

    /**
     * Sends the image data to the backend API endpoint.
     * @param {string} base64Image The Base64-encoded image string.
     * @returns {Promise<Array>} A promise that resolves with the array of analysis results.
     */
    const analyzeImageWithAI = async (base64Image) => {
        // The backend is running on localhost port 5000
        const apiEndpoint = '/analyze-image';

        const response = await fetch(apiEndpoint, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ image: base64Image }),
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || `HTTP error! Status: ${response.status}`);
        }

        return response.json();
    };

    /**
     * Creates and injects the result cards into the DOM.
     * @param {Array<Object>} results The array of result objects from the API.
     */
    const displayResults = (results) => {
        // If there are no results, show a message
        if (!results || results.length === 0) {
            resultsContainer.innerHTML = '<p class="error-message">No objects were identified, or the AI is feeling shy. Please try another image.</p>';
        } else {
            // Create a card for each result
            results.forEach(result => {
                const card = document.createElement('div');
                card.className = 'result-card';
                card.innerHTML = `
                    <div class="card-content">
                        <h2 class="object-name">${result.object || 'Unknown Entity'}</h2>
                        <p class="object-thought">“${result.thought || '...silence...'}”</p>
                    </div>
                `;
                resultsContainer.appendChild(card);
            });
        }
        
        // Make the results container visible with a fade-in animation
        resultsContainer.classList.add('visible');
        // Show the upload area again for another analysis
        uploadArea.classList.remove('hidden');
    };

    /**
     * Displays an error message in the results container.
     * @param {Error} error The error object.
     */
    const displayError = (error) => {
        console.error('Analysis failed:', error);
        resultsContainer.innerHTML = `<div class="result-card error-card"><p>Error: ${error.message}</p></div>`;
        resultsContainer.classList.add('visible');
        // Show the upload area again so the user can try again
        uploadArea.classList.remove('hidden');
    };
});
