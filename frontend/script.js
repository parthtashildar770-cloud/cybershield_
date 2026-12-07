
const API_URL = "https://cybershield-7z7a.onrender.com/api";

// Risk meter colours
const COLORS = {
    green: "#2e7d32",
    yellow: "#f9a825",
    orange: "#ef6c00",
    red: "#c62828"
};

const FAKE_SEGMENTS = [
    [0, 25, COLORS.green],
    [25, 50, COLORS.yellow],
    [50, 75, COLORS.orange],
    [75, 100, COLORS.red]
];

// Escape text before inserting it into HTML
function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

// Get the colour for a risk score
function getRiskColor(score) {
    if (score < 25) return COLORS.green;
    if (score < 50) return COLORS.yellow;
    if (score < 75) return COLORS.orange;
    return COLORS.red;
}

// Generate a semicircular meter segment
function createSegment(start, end, color) {
    const CX = 150;
    const CY = 150;
    const R = 104;
    const THICK = 24;
    const RC = 5;
    const GAP = 6;

    const outer = R + THICK / 2 - RC;
    const inner = R - THICK / 2 + RC;
    const trim = RC / R + GAP / R / 2;

    const a0 = Math.PI * (1 - start / 100) -
        (start === 0 ? RC / R : trim);

    const a1 = Math.PI * (1 - end / 100) +
        (end === 100 ? RC / R : trim);

    function point(angle, radius) {
        return {
            x: CX + radius * Math.cos(angle),
            y: CY - radius * Math.sin(angle)
        };
    }

    const p1 = point(a0, outer);
    const p2 = point(a1, outer);
    const p3 = point(a1, inner);
    const p4 = point(a0, inner);

    return `
        <path d="
            M ${p1.x} ${p1.y}
            A ${outer} ${outer} 0 0 1 ${p2.x} ${p2.y}
            L ${p3.x} ${p3.y}
            A ${inner} ${inner} 0 0 0 ${p4.x} ${p4.y}
            Z
        "
        fill="${color}"
        stroke="${color}"
        stroke-width="${2 * RC}"
        stroke-linejoin="round"/>
    `;
}

// Create the single risk meter
function createRiskMeter(score, category) {
    score = Math.max(0, Math.min(100, Math.round(Number(score) || 0)));

    const safeScore = 100 - score;
    const color = getRiskColor(score);

    const arcs = FAKE_SEGMENTS.map(segment =>
        createSegment(segment[0], segment[1], segment[2])
    ).join("");

    const angle = Math.PI * (1 - score / 100);

    const needleX = 150 + 96 * Math.cos(angle);
    const needleY = 150 - 96 * Math.sin(angle);

    const textColor = color === COLORS.yellow
        ? "#1f2937"
        : "#ffffff";

    const subtitle =
        `${String(category || "UNKNOWN").toUpperCase()} RISK - ${safeScore}% SAFE`;

    const pillWidth = Math.max(180, subtitle.length * 7.5 + 24);

    return `
        <div class="risk-meter-container">

            <h3>Security Risk Assessment</h3>

            <svg viewBox="0 0 300 260"
                 class="risk-meter-svg"
                 role="img"
                 aria-label="Risk score ${score} percent, safe score ${safeScore} percent">

                ${arcs}

                <line
                    x1="150"
                    y1="150"
                    x2="${needleX}"
                    y2="${needleY}"
                    stroke="white"
                    stroke-width="9"
                    stroke-linecap="round"
                />

                <line
                    x1="150"
                    y1="150"
                    x2="${needleX}"
                    y2="${needleY}"
                    stroke="#1e293b"
                    stroke-width="5"
                    stroke-linecap="round"
                />

                <circle
                    cx="150"
                    cy="150"
                    r="12"
                    fill="#1e293b"
                    stroke="white"
                    stroke-width="3"
                />

                <text x="46" y="176"
                      font-size="11"
                      fill="#8892a6"
                      text-anchor="middle">SAFE</text>

                <text x="254" y="176"
                      font-size="11"
                      fill="#8892a6"
                      text-anchor="middle">RISK</text>

                <text x="150" y="207"
                      font-size="44"
                      font-weight="300"
                      fill="${color}"
                      text-anchor="middle">
                    ${score}<tspan font-size="24">%</tspan>
                </text>

                <rect
                    x="${150 - pillWidth / 2}"
                    y="220"
                    width="${pillWidth}"
                    height="28"
                    rx="14"
                    fill="${color}"
                />

                <text
                    x="150"
                    y="239"
                    font-size="12"
                    font-weight="700"
                    letter-spacing="0.5"
                    fill="${textColor}"
                    text-anchor="middle">
                    ${escapeHTML(subtitle)}
                </text>

            </svg>

            <p class="safe-percentage">
                Safe Score: <strong>${safeScore}%</strong>
            </p>

        </div>
    `;
}

// Display scan results
function displayResult(result, output) {
    if (!result || typeof result !== "object") {
        throw new Error("Invalid result received from backend.");
    }

    const reasons = Array.isArray(result.reasons)
        ? result.reasons
        : [];

    const links = Array.isArray(result.links_found)
        ? result.links_found
        : [];

    const reasonsHTML = reasons.length
        ? reasons.map(reason =>
            `<li>${escapeHTML(reason)}</li>`
          ).join("")
        : "<li>No major warning signs reported.</li>";

    const linksHTML = links.length
        ? `
            <h4>Links Found</h4>
            <ul>
                ${links.map(link =>
                    `<li>${escapeHTML(link)}</li>`
                ).join("")}
            </ul>
          `
        : "";

    output.innerHTML = `
        <div class="result-card">

            ${createRiskMeter(
                result.risk_score,
                result.risk_category
            )}

            <div class="result-details">

                <h3>Scan Result</h3>

                <p>
                    <strong>Risk Category:</strong>
                    ${escapeHTML(result.risk_category || "Unknown")}
                </p>

                <p>
                    <strong>ML Probability:</strong>
                    ${escapeHTML(result.ml_probability ?? "N/A")}
                </p>

                <h4>Warning Signs</h4>
                <ul>${reasonsHTML}</ul>

                ${linksHTML}

                <h4>Explanation</h4>
                <p>${escapeHTML(result.explanation || "No explanation available.")}</p>

                <h4>Safety Advice</h4>
                <p>${escapeHTML(result.advice || "Stay cautious online.")}</p>

            </div>
        </div>
    `;
}

// Handle API requests
async function sendScanRequest(endpoint, payload, output) {
    output.innerHTML = "<p class='loading'>Scanning... Please wait.</p>";

    try {
        const response = await fetch(`${API_URL}/${endpoint}`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Scanning failed.");
        }

        if (data.status !== "success" || !data.result) {
            throw new Error(data.message || "Invalid backend response.");
        }

        displayResult(data.result, output);

    } catch (error) {
        console.error("CyberShield error:", error);

        output.innerHTML = `
            <p class="error-message">
                ${escapeHTML(error.message)}
                <br><br>
                Check whether the Flask backend is running.
            </p>
        `;
    }
}

// Scan URL
async function scanURL() {
    const input = document.getElementById("urlInput");
    const output = document.getElementById("urlResult");

    if (!input || !output) {
        console.error("URL input or result element not found.");
        return;
    }

    const url = input.value.trim();

    if (!url) {
        output.innerHTML =
            "<p class='error-message'>Please enter a URL.</p>";
        return;
    }

    await sendScanRequest(
        "scan-url",
        { url: url },
        output
    );
}

// Scan message
async function scanMessage() {
    const input = document.getElementById("messageInput");
    const output = document.getElementById("messageResult");

    if (!input || !output) {
        console.error("Message input or result element not found.");
        return;
    }

    const message = input.value.trim();

    if (!message) {
        output.innerHTML =
            "<p class='error-message'>Please enter a message.</p>";
        return;
    }

    await sendScanRequest(
        "scan-message",
        { message: message },
        output
    );
}

// Connect buttons
document.addEventListener("DOMContentLoaded", function () {

    const urlButton = document.getElementById("scanUrlBtn");
    const messageButton = document.getElementById("scanMessageBtn");

    if (urlButton) {
        urlButton.addEventListener("click", scanURL);
    }

    if (messageButton) {
        messageButton.addEventListener("click", scanMessage);
    }

    console.log("CyberShield frontend initialized successfully.");

});
