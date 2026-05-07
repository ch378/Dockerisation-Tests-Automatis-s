const API_URL = "http://localhost:8000";

function showJSON(elementId, data) {
    document.getElementById(elementId).textContent = JSON.stringify(data, null, 2);
}

function showError(elementId, error) {
    document.getElementById(elementId).textContent = "Erreur : " + error;
}

function setQuestion(question) {
    document.getElementById("questionInput").value = question;
}

async function checkHealth() {
    try {
        const response = await fetch(`${API_URL}/health`);
        const data = await response.json();

        showJSON("healthResult", {
            status: response.status,
            output: data
        });

    } catch (error) {
        showError("healthResult", error.message);
    }
}

async function ingestFolder() {
    try {
        document.getElementById("ingestFolderResult").textContent =
            "Indexation en cours... Cela peut prendre du temps pour les PDF.";

        const response = await fetch(`${API_URL}/ingest-folder`, {
            method: "POST"
        });

        const data = await response.json();

        showJSON("ingestFolderResult", {
            status: response.status,
            output: data
        });

    } catch (error) {
        showError("ingestFolderResult", error.message);
    }
}

async function askQuestion() {
    try {
        const question = document.getElementById("questionInput").value.trim();
        const topK = parseInt(document.getElementById("topKInput").value);

        if (!question) {
            alert("Écris une question avant d’envoyer.");
            return;
        }

        const payload = {
            question: question,
            top_k: topK
        };

        document.getElementById("answerBox").textContent = "Recherche dans les documents...";
        document.getElementById("sourcesBox").innerHTML = "";
        document.getElementById("chatResult").textContent = "";

        const response = await fetch(`${API_URL}/chat`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (response.ok) {
            document.getElementById("answerBox").textContent =
                data.answer || "Aucune réponse générée.";

            displaySources(data.used_context || []);
        } else {
            document.getElementById("answerBox").textContent =
                data.detail || "Erreur pendant la génération de réponse.";
        }

        showJSON("chatResult", {
            status: response.status,
            input: payload,
            output: data
        });

    } catch (error) {
        document.getElementById("answerBox").textContent = "Erreur : " + error.message;
        showError("chatResult", error.message);
    }
}

function displaySources(sources) {
    const sourcesBox = document.getElementById("sourcesBox");

    if (!sources || sources.length === 0) {
        sourcesBox.textContent = "Aucune source trouvée.";
        return;
    }

    sourcesBox.innerHTML = "";

    sources.forEach((source, index) => {
        const item = document.createElement("div");
        item.className = "source-item";

        const fileName = source.file_name || "Fichier inconnu";
        const score = source.score !== undefined ? source.score : "N/A";
        const content = source.content || "";

        item.innerHTML = `
            <strong>Source ${index + 1}</strong><br>
            <span>Fichier : ${fileName}</span><br>
            <span class="source-score">Score : ${score}</span>
            <p>${content.substring(0, 500)}${content.length > 500 ? "..." : ""}</p>
        `;

        sourcesBox.appendChild(item);
    });
}

async function deleteDocuments() {
    try {
        const response = await fetch(`${API_URL}/documents`, {
            method: "DELETE"
        });

        const data = await response.json();

        showJSON("deleteResult", {
            status: response.status,
            output: data
        });

        document.getElementById("answerBox").textContent =
            "Documents supprimés de Redis. Il faut refaire /ingest-folder.";
        document.getElementById("sourcesBox").innerHTML = "";

    } catch (error) {
        showError("deleteResult", error.message);
    }
}