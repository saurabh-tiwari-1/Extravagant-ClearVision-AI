"use strict";

// ==========================================
// EXTRAVAGANT CLEARVISION AI
// Existing Flask /analyze integration
// ==========================================


// 1. DOM ELEMENTS

const uploadForm = document.getElementById("uploadForm");
const imageInput = document.getElementById("imageInput");
const uploadArea = document.getElementById("uploadArea");

const previewContainer = document.getElementById("previewContainer");
const imagePreview = document.getElementById("imagePreview");
const fileName = document.getElementById("fileName");

const analyzeBtn = document.getElementById("analyzeBtn");
const loading = document.getElementById("loading");
const errorMessage = document.getElementById("errorMessage");
const resultsSection = document.getElementById("resultsSection");

const enhancedSection = document.getElementById("enhancedResult");
const originalResultImage = document.getElementById("originalResultImage");
const enhancedResultImage = document.getElementById("enhancedResultImage");
const downloadEnhanced = document.getElementById("downloadEnhanced");

let previewURL = null;
let resultOriginalURL = null;

const allowedTypes = [
    "image/jpeg",
    "image/png",
    "image/webp"
];

const maxFileSize = 10 * 1024 * 1024;


// 2. ERROR HANDLING

function showError(message) {
    errorMessage.textContent = message;
    errorMessage.classList.remove("hidden");
}

function hideError() {
    errorMessage.textContent = "";
    errorMessage.classList.add("hidden");
}

function releaseObjectURL(url) {
    if (url) {
        URL.revokeObjectURL(url);
    }
}


// 3. IMAGE SELECTION AND PREVIEW

function handleSelectedFile(file) {

    hideError();

    resultsSection.classList.add("hidden");
    enhancedSection.classList.add("hidden");

    if (!file) {
        previewContainer.classList.add("hidden");
        return;
    }


    // Validate file type

    if (!allowedTypes.includes(file.type)) {

        showError(
            "Please select a valid JPG, JPEG, PNG or WEBP image."
        );

        imageInput.value = "";
        previewContainer.classList.add("hidden");

        return;
    }


    // Validate file size

    if (file.size > maxFileSize) {

        showError(
            "Image size must be smaller than 10 MB."
        );

        imageInput.value = "";
        previewContainer.classList.add("hidden");

        return;
    }


    // Release old image preview URL

    releaseObjectURL(previewURL);


    // Create new image preview

    previewURL = URL.createObjectURL(file);

    imagePreview.src = previewURL;

    fileName.textContent = file.name;

    previewContainer.classList.remove("hidden");

}


// Listen for file selection

imageInput.addEventListener("change", function () {

    handleSelectedFile(this.files[0]);

});


// 4. DRAG AND DROP IMAGE UPLOAD

["dragenter", "dragover"].forEach((eventName) => {

    uploadArea.addEventListener(eventName, (event) => {

        event.preventDefault();
        event.stopPropagation();

        uploadArea.classList.add("is-dragging");

    });

});


["dragleave", "drop"].forEach((eventName) => {

    uploadArea.addEventListener(eventName, (event) => {

        event.preventDefault();
        event.stopPropagation();

        uploadArea.classList.remove("is-dragging");

    });

});


uploadArea.addEventListener("drop", (event) => {

    const file = event.dataTransfer?.files?.[0];

    if (!file) {
        return;
    }

    const transfer = new DataTransfer();

    transfer.items.add(file);

    imageInput.files = transfer.files;

    handleSelectedFile(file);

});


// 5. IMAGE ANALYSIS REQUEST

uploadForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const file = imageInput.files[0];


    if (!file) {

        showError(
            "Please select a road image first."
        );

        return;
    }


    const formData = new FormData();

    formData.append("image", file);


    hideError();

    resultsSection.classList.add("hidden");
    enhancedSection.classList.add("hidden");

    loading.classList.remove("hidden");

    analyzeBtn.disabled = true;

    analyzeBtn.innerHTML =
        "<span>Analyzing image...</span><span aria-hidden=\"true\">◌</span>";


    try {

        const response = await fetch("/analyze", {

            method: "POST",

            body: formData

        });


        let data;

        try {

            data = await response.json();

        } catch {

            throw new Error(
                "The server returned an unreadable response. Check the Flask terminal for details."
            );

        }


        if (!response.ok || !data.success) {

            throw new Error(
                data.error || "Image analysis failed. Please try again."
            );

        }


        // Display computer vision results

        displayResults(data);


        // Display enhanced image

        displayEnhancedImage(data, file);


    } catch (error) {

        console.error(
            "ClearVision AI error:",
            error
        );

        showError(
            error.message || "Something went wrong. Please try again."
        );

    } finally {

        loading.classList.add("hidden");

        analyzeBtn.disabled = false;

        analyzeBtn.innerHTML =
            "<span>Analyze with ClearVision AI</span><span aria-hidden=\"true\">↗</span>";

    }

});


// 6. DISPLAY COMPUTER VISION RESULTS

function displayResults(data) {

    const analysis = data.analysis || {};


    document.getElementById("brightness").textContent =
        analysis.brightness ?? "N/A";


    document.getElementById("contrast").textContent =
        analysis.contrast ?? "N/A";


    document.getElementById("saturation").textContent =
        analysis.saturation ?? "N/A";


    document.getElementById("hazeIndicator").textContent =
        analysis.haze_indicator != null
            ? `${analysis.haze_indicator}/100`
            : "N/A";


    document.getElementById("visibility").textContent =
        analysis.visibility ?? "N/A";


    document.getElementById("risk").textContent =
        analysis.risk ?? "N/A";


    document.getElementById("analysisWarning").textContent =
        analysis.warning ||
        "These values are preliminary visual estimates.";


    // Display Adaption AI recommendation

    document.getElementById("recommendation").innerHTML =
        formatRecommendation(data.recommendation);


    resultsSection.classList.remove("hidden");


    resultsSection.scrollIntoView({

        behavior: "smooth",

        block: "start"

    });

}


// 7. FORMAT AI MARKDOWN RESPONSE SAFELY

function formatRecommendation(markdown) {

    if (typeof markdown !== "string" || !markdown.trim()) {

        return "<p>No recommendations are available for this image.</p>";

    }


    // Escape HTML to prevent injected scripts

    const escapeHTML = (text) => {

        return text.replace(/[&<>"']/g, (character) => ({

            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"

        })[character]);

    };


    // Format bold and italic Markdown

    const formatInline = (text) => {

        return text

            .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")

            .replace(/\*(.*?)\*/g, "<em>$1</em>");

    };


    const lines = escapeHTML(markdown).split(/\r?\n/);

    let html = "";

    let inList = false;


    function closeList() {

        if (inList) {

            html += "</ul>";

            inList = false;

        }

    }


    for (const rawLine of lines) {

        const line = rawLine.trim();


        // Empty lines and separators

        if (!line || line === "***" || line === "---") {

            closeList();

            continue;

        }


        // H3 headings

        if (line.startsWith("### ")) {

            closeList();

            html += `<h3>${formatInline(line.slice(4))}</h3>`;

            continue;

        }


        // H2 and H1 headings

        if (line.startsWith("## ") || line.startsWith("# ")) {

            closeList();

            const heading = line.startsWith("## ")
                ? line.slice(3)
                : line.slice(2);

            html += `<h2>${formatInline(heading)}</h2>`;

            continue;

        }


        // Bullet points

        if (/^[-*]\s+/.test(line)) {

            if (!inList) {

                html += "<ul>";

                inList = true;

            }

            html += `<li>${formatInline(
                line.replace(/^[-*]\s+/, "")
            )}</li>`;

            continue;

        }


        // Numbered points

        const numbered = line.match(/^\d+[.)]\s+(.+)/);

        if (numbered) {

            closeList();

            html += `<p class="recommendation-point">
                ${formatInline(numbered[1])}
            </p>`;

            continue;

        }


        closeList();

        html += `<p>${formatInline(line)}</p>`;

    }


    closeList();

    return html;

}


// 8. DISPLAY ENHANCED IMAGE

function displayEnhancedImage(data, originalFile) {

    if (!data.enhanced_image) {

        enhancedSection.classList.add("hidden");

        if (data.enhancement_error) {

            console.warn(
                "Image enhancement:",
                data.enhancement_error
            );

        }

        return;

    }


    // Release old original image URL

    releaseObjectURL(resultOriginalURL);


    // Display original image

    resultOriginalURL = URL.createObjectURL(originalFile);

    originalResultImage.src = resultOriginalURL;


    // Hide enhanced section until the image loads

    enhancedSection.classList.add("hidden");


    enhancedResultImage.onload = function () {

        enhancedSection.classList.remove("hidden");

        enhancedSection.scrollIntoView({

            behavior: "smooth",

            block: "start"

        });

    };


    enhancedResultImage.onerror = function () {

        enhancedSection.classList.add("hidden");

        showError(
            "The enhanced image could not be loaded. Check the Flask uploads route and returned image URL."
        );

        console.error(
            "Enhanced image loading failed:",
            enhancedResultImage.src
        );

    };


    // Add cache-busting query parameter

    const imageURL = new URL(
        data.enhanced_image,
        window.location.origin
    );

    imageURL.searchParams.set("t", Date.now());

    enhancedResultImage.src = imageURL.href;


    // Download button

    downloadEnhanced.href = data.enhanced_image;

    downloadEnhanced.download =
        "ClearVision-AI-Enhanced.png";

    downloadEnhanced.classList.remove("hidden");

}


// 9. CLEANUP OBJECT URLS

window.addEventListener("beforeunload", () => {

    releaseObjectURL(previewURL);

    releaseObjectURL(resultOriginalURL);

});

/* =====================================
   CLEARVISION 3D CAROUSEL
===================================== */

document.addEventListener("DOMContentLoaded", function () {

    const cards = document.querySelectorAll(".carousel-card");
    const nextButton = document.getElementById("carouselNext");
    const prevButton = document.getElementById("carouselPrev");
    const currentCounter = document.getElementById("carouselCurrent");

    if (!cards.length || !nextButton || !prevButton) return;

    let currentIndex = 0;

    function updateCarousel() {

        const total = cards.length;

        cards.forEach((card, index) => {

            card.classList.remove(
                "active",
                "prev",
                "next",
                "far-prev",
                "far-next"
            );

            const position = (index - currentIndex + total) % total;

            if (position === 0) {
                card.classList.add("active");
            } else if (position === 1) {
                card.classList.add("next");
            } else if (position === total - 1) {
                card.classList.add("prev");
            } else if (position === 2) {
                card.classList.add("far-next");
            } else if (position === total - 2) {
                card.classList.add("far-prev");
            }

        });

        currentCounter.textContent = String(currentIndex + 1).padStart(2, "0");
    }

    nextButton.addEventListener("click", function () {
        currentIndex = (currentIndex + 1) % cards.length;
        updateCarousel();
    });

    prevButton.addEventListener("click", function () {
        currentIndex = (currentIndex - 1 + cards.length) % cards.length;
        updateCarousel();
    });

    updateCarousel();

});
