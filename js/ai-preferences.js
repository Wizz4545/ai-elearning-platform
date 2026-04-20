document.querySelector(".ai-form").addEventListener("submit", function (e) {
    e.preventDefault();

    const preferences = {
        pace: document.querySelector('input[name="pace"]:checked').value,
        learningStyle: document.getElementById("learningStyle").value,
        difficulty: document.getElementById("difficultyAdaptation").checked,
        recommendMaterials: document.getElementById("recommendMaterials").checked,
        suggestRevision: document.getElementById("suggestRevision").checked,
        feedback: document.querySelector('input[name="feedback"]:checked').value
    };

    localStorage.setItem("aiPreferences", JSON.stringify(preferences));

    alert("AI preferences saved successfully!");
});

window.addEventListener("load", function () {
    const savedPreferences = localStorage.getItem("aiPreferences");

    if (!savedPreferences) return;

    const prefs = JSON.parse(savedPreferences);

    document.querySelector(`input[name="pace"][value="${prefs.pace}"]`).checked = true;
    document.getElementById("learningStyle").value = prefs.learningStyle;
    document.getElementById("difficultyAdaptation").checked = prefs.difficulty;
    document.getElementById("recommendMaterials").checked = prefs.recommendMaterials;
    document.getElementById("suggestRevision").checked = prefs.suggestRevision;
    document.querySelector(`input[name="feedback"][value="${prefs.feedback}"]`).checked = true;
});
