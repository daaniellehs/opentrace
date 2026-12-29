"use strict";

// Retrieve HTML elements by their unique identifiers.
const byId = id => document.getElementById(id);

const form = byId("search-form");
const input = byId("doi-input");
const button = byId("search-button");
const example = byId("example-doi");
const errorBox = byId("error-message");
const loading = byId("loading-section");
const results = byId("results-section");
const indicators = byId("indicators");
const expand = byId("expand-all");


// Define indicator labels and display order.
const labels = {
    open_access: "Open access",
    preregistration: "Preregistration",
    registered_report: "Registered report",
    preprint: "Preprint",
    open_materials: "Open materials",
    open_code: "Open analysis code",
    open_data: "Open data",
};


// Define SVG paths for open science indicators.
const icons = {
    open_access:
        "M6 10V7A6 6 0 0 1 18 7 M4 10H20V22H4Z M12 14V18",

    preregistration:
        "M9 5H5V21H19V5H15 M9 2H15V7H9Z M8 14L11 17L16 11",

    registered_report:
        "M5 2H14L19 7V22H5Z M14 2V7H19 M9 12H15 M9 16H15",

    preprint:
        "M6 18H3V3H15V6 M7 7H20V22H7Z M10 12H17 M10 16H15",

    open_materials:
        "M2 5H10L12 8H22V20H2Z M2 11H22",

    open_code:
        "M7 6L1 12L7 18 M17 6L23 12L17 18 M14 3L10 21",

    open_data:
        "M3 6A9 3 0 0 0 21 6A9 3 0 0 0 3 6V18A9 3 0 0 0 21 18V6 M3 12A9 3 0 0 0 21 12",
};


// Map assessment statuses to labels and CSS classes.
const statuses = {
    adoption_verified: ["Verified", "verified"],
    adoption_reported: ["Adoption reported", "reported"],
    not_adopted: ["Not adopted", "negative"],
    conflicting_evidence: ["Conflicting evidence", "conflicting"],
    no_evidence_found: ["No evidence found", "unknown"],
    retrieval_incomplete: ["Retrieval incomplete", "incomplete"],
};


// Identify the publication retrieval endpoint from FastAPI.
let endpoint;

async function getEndpoint(signal) {
    if (endpoint) return endpoint;

    const response = await fetch("/openapi.json", { signal });

    if (!response.ok) throw new Error();

    const { paths } = await response.json();

    endpoint = Object.keys(paths).find(path => {
        const schema = paths[path].post?.responses?.["200"]
            ?.content?.["application/json"]?.schema;

        return path.startsWith("/api/publications") &&
            schema?.$ref?.endsWith("/PublicationResponse");
    });

    if (!endpoint) throw new Error();

    return endpoint;
}


// Create text elements without interpreting external HTML.
function paragraph(parent, text, style = "") {
    if (!text) return;

    const p = document.createElement("p");

    p.className = style;
    p.textContent = text;

    parent.append(p);
}


// Create links to external evidence sources.
function link(parent, url, label = url) {
    if (!url || !/^https?:\/\//i.test(url)) return;

    const a = document.createElement("a");

    a.href = url;
    a.textContent = label + " ↗";
    a.target = "_blank";
    a.rel = "noopener noreferrer";

    parent.append(a);
}


// Determine the appropriate status label and appearance.
function statusFor(key, item) {
    if (!item) return ["Not assessed", "unknown"];

    if (key === "open_access") {
        if (item.is_open == null) return ["Unknown", "unknown"];
        if (!item.is_open) return ["No open access identified", "unknown"];

        const category = item.category || "Open";

        return [
            category[0].toUpperCase() + category.slice(1),
            "verified"
        ];
    }

    if (key === "preprint") {
        return item.identified
            ? ["Identified", "reported"]
            : statuses.no_evidence_found;
    }

    if (item.status === "adoption_verified") {
        return [
            key === "preregistration"
                ? "Registration found"
                : "Files found",
            "verified"
        ];
    }

    return statuses[item.status] || ["Unknown", "unknown"];
}


// Draw each indicator using its SVG path.
function createIcon(key) {
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    const path = document.createElementNS(ns, "path");

    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("width", "21");
    svg.setAttribute("height", "21");
    svg.setAttribute("fill", "none");
    svg.setAttribute("stroke", "currentColor");
    svg.setAttribute("stroke-width", "1.8");
    svg.setAttribute("stroke-linecap", "round");
    svg.setAttribute("stroke-linejoin", "round");

    path.setAttribute("d", icons[key]);

    svg.append(path);

    return svg;
}


// Populate an expandable open science indicator.
function renderIndicator(key, item) {
    const row = byId("indicator-template")
        .content.firstElementChild.cloneNode(true);

    const badge = row.querySelector(".indicator-status");
    const content = row.querySelector(".evidence-items");

    const [label, style] = statusFor(key, item);

    // Display the indicator name, icon and classification.
    row.querySelector(".indicator-name").textContent = labels[key];
    row.querySelector(".indicator-icon").append(createIcon(key));

    badge.textContent = label;
    badge.classList.add("status-" + style);

    // Display open access information.
    if (key === "open_access" && item) {
        paragraph(
            content,
            "Access classification from " + item.source
        );

        link(content, item.url, "View open copy");
    }

    // Display identified preprint locations.
    for (const location of item?.locations || []) {
        link(
            content,
            location.url,
            location.repository || "View preprint"
        );
    }

    // Display supporting statements and repository references.
    for (const record of item?.evidence || []) {
        const block = document.createElement("div");

        block.className = "evidence-item";

        paragraph(block, record.statement);

        // Remove duplicate links within each evidence record.
        const urls = new Set(record.repository_urls || []);

        if (record.source_url) {
            urls.add(record.source_url);
        }

        for (const url of urls) {
            link(block, url);
        }

        // Preserve evidence provenance and retrieval time.
        const date = record.retrieved_at
            ? " · " + new Date(record.retrieved_at).toLocaleString()
            : "";

        paragraph(
            block,
            record.source + date,
            "evidence-source"
        );

        content.append(block);
    }

    // Communicate missing evidence.
    if (!content.childElementCount) {
        paragraph(content, label);
    }

    // Display indicator-specific limitations.
    for (const note of item?.limitations || []) {
        paragraph(
            row.querySelector(".indicator-limitations"),
            note
        );
    }

    row.addEventListener("toggle", updateExpandLabel);

    indicators.append(row);
}


// Populate publication metadata and evidence.
function renderPublication({ metadata: m, evidence: e }) {

    // Display bibliographic metadata.
    byId("publication-type").textContent =
        m.publication_type || "Publication";

    byId("publication-title").textContent =
        m.title || "Title unavailable";

    byId("publication-authors").textContent =
        m.authors.map(author => author.name).join(", ")
        || "Authors unavailable";

    byId("publication-outlet").textContent =
        m.publication_outlet || "Outlet unavailable";

    byId("publication-year").textContent =
        m.year ?? "Year unavailable";

    byId("publication-source").textContent = m.source;

    byId("publication-abstract").textContent =
        m.abstract || "Abstract unavailable.";

    document.querySelector(".abstract-section").open = false;

    // Construct the publication DOI link.
    const doi = byId("publication-doi");

    doi.href = "https://doi.org/" +
        m.doi.split("/").map(encodeURIComponent).join("/");

    doi.textContent = m.doi + " ↗";

    // Replace previous indicators with the current assessment.
    indicators.replaceChildren();

    for (const key of Object.keys(labels)) {
        renderIndicator(key, e[key]);
    }

    updateExpandLabel();

    // Communicate repository and manuscript limitations.
    const notes = byId("retrieval-limitations");

    notes.replaceChildren();

    // Consolidate OSF retrieval limitations.
    const warnings = e.osf?.warnings || [];

    const limitReached = warnings.some(
        warning => /first \d+ pages/i.test(warning)
    );

    const retrievalFailed = warnings.some(
        warning => !/first \d+ pages/i.test(warning)
    );

    if (retrievalFailed) {
        paragraph(
            notes,
            "Some OSF resources could not be retrieved or verified. The assessment may be incomplete."
        );
    }

    if (limitReached) {
        paragraph(
            notes,
            "Some OSF listings exceeded the inspection limit. Additional research outputs may be available."
        );
    }

    // Distinguish open access from manuscript retrieval.
    if (e.manuscript_status && e.manuscript_status !== "retrieved") {
        paragraph(
            notes,
            e.open_access?.is_open
                ? "This publication is openly accessible, but OpenTrace could not retrieve its full text. Some practices may remain unidentified."
                : "OpenTrace could not retrieve the full manuscript. Some practices may remain unidentified."
        );
    }

    notes.hidden = !notes.childElementCount;

    // Activate the results layout.
    document.body.classList.add("has-results");

    results.hidden = false;

    byId("publication-title").focus();
}


// Update the expand or collapse button.
function updateExpandLabel() {
    expand.textContent =
        indicators.querySelector("details:not([open])")
            ? "Expand all"
            : "Collapse all";
}


// Expand or collapse all indicators simultaneously.
expand.addEventListener("click", () => {
    const open = Boolean(
        indicators.querySelector("details:not([open])")
    );

    for (const row of indicators.children) {
        row.open = open;
    }

    updateExpandLabel();
});


// Submit the example publication automatically.
example.addEventListener("click", () => {
    input.value = example.textContent.trim();
    form.requestSubmit();
});


// Display errors while preserving the original DOI.
function showError(message) {
    errorBox.textContent = message;
    errorBox.hidden = false;
    input.focus();
}


// Create the refresh assessment button.
const refreshButton = document.createElement("button");

refreshButton.type = "button";
refreshButton.textContent = "↻ Refresh assessment";
refreshButton.className = "refresh-button";

byId("publication-doi").after(refreshButton);


// Submit a regular publication search.
form.addEventListener("submit", event => {
    event.preventDefault();
    searchPublication(input.value.trim());
});


// Refresh the currently displayed publication.
refreshButton.addEventListener("click", () => {
    const doi = byId("publication-doi").textContent
        .replace("↗", "")
        .trim();

    input.value = doi;
    searchPublication(doi, true);
});


// Retrieve publication information without reloading the page.
async function searchPublication(doi, refresh = false) {
    if (button.disabled) return;

    const invalid =
        "No valid DOI was entered. Please try again.";

    // Reset previous results and errors.
    errorBox.hidden = true;
    results.hidden = true;

    document.body.classList.remove("has-results");

    if (!doi) return showError(invalid);

    // Prevent simultaneous submissions.
    button.disabled = true;
    example.disabled = true;
    refreshButton.disabled = true;
    input.readOnly = true;

    loading.hidden = false;

    // Keep the loading indicator visible on mobile devices.
    if (window.matchMedia("(max-width: 768px)").matches) {
        input.blur();

        loading.scrollIntoView({
            behavior: "instant",
            block: "center"
        });
    }

    // Limit the duration of the request.
    const controller = new AbortController();

    const timer = setTimeout(
        () => controller.abort(),
        60000
    );

    try {
        const signal = controller.signal;

        const url = new URL(
            await getEndpoint(signal),
            window.location.origin
        );

        // Bypass cached results when refreshing.
        if (refresh) {
            url.searchParams.set("refresh", "true");
        }

        // Submit the DOI to the FastAPI backend.
        const response = await fetch(url, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ doi }),
            signal
        });

        // Communicate request limits and remaining waiting time.
        if (response.status === 429) {
            const seconds = response.headers.get("Retry-After") || 60;

            return showError(
                `Too many requests. Please try again in ${seconds} seconds.`
            );
        }

        // Handle validation and retrieval errors.
        if (response.status === 422) {
            return showError(invalid);
        }

        if (response.status === 404) {
            return showError(
                "Publication not found. Check the DOI."
            );
        }

        if (!response.ok) {
            throw new Error();
        }

        // Display the retrieved publication.
        const publication = await response.json();

        renderPublication(publication);

    } catch (error) {
        console.error(error);

        showError(
            error.name === "AbortError"
                ? "The search timed out. Please try again."
                : "Unable to retrieve this publication. Please try again later."
        );

    } finally {
        // Restore the search interface.
        clearTimeout(timer);

        loading.hidden = true;

        button.disabled = false;
        example.disabled = false;
        refreshButton.disabled = false;
        input.readOnly = false;
    }
}

// Clear the previous DOI when starting a new search.
input.addEventListener("focus", () => {
    if (!results.hidden && !input.readOnly) {
        input.value = "";
    }
});