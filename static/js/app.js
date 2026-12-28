
const messageInput = document.getElementById("message");
const chatBox = document.getElementById("chatBox");
const sendButton = document.getElementById("send-btn");
const micButton = document.getElementById("mic-btn");
const statusText = document.getElementById("speech-status");
const voiceModeButton = document.getElementById("voice-mode-btn");
const stopSpeechButton = document.getElementById("stop-speech-btn");
const learnerLevel = document.getElementById("learner-level");

let recognition = null;
let isListening = false;
let isSpeaking = false;
let voiceMode = false;
let isProcessing = false;



// ==================================================
// 1. ADD USER MESSAGE
// ==================================================

function addMessage(text, type) {

    const message = document.createElement("div");

    message.className = `message ${type}`;

    message.textContent = text;

    chatBox.appendChild(message);

    chatBox.scrollTop = chatBox.scrollHeight;
}


// ==================================================
// 2. CREATE RESPONSE ELEMENT
// ==================================================

function createResponseElement(className, text) {

    if (
        !text ||
        typeof text !== "string"
    ) {
        return null;
    }

    const element = document.createElement("div");

    element.className = className;

    element.textContent = text;

    return element;
}


// ==================================================
// 3. DISPLAY STRUCTURED AI RESPONSE
// ==================================================

function displayAIResponse(data) {

    const message = document.createElement("div");

    message.className = "message assistant";

    // AI heading
    const heading = document.createElement("div");

    heading.className = "message-label";

    heading.textContent = "LinguaAI";

    message.appendChild(heading);


    // Main AI response
    const responseText = createResponseElement(
        "message-content",
        data.response || "I could not generate a response."
    );

    if (responseText) {
        message.appendChild(responseText);
    }


    // Grammar correction
    const correction = data.correction;

    if (
        correction &&
        typeof correction === "object" &&
        typeof correction.corrected === "string" &&
        correction.corrected.trim()
    ) {

        const correctionCard = document.createElement("div");

        correctionCard.className =
            "learning-card correction-card";

        const title = document.createElement("h6");

        title.textContent = "✏️ Grammar Correction";

        correctionCard.appendChild(title);


        if (correction.original) {

            const original = document.createElement("p");

            original.className = "original-text";

            original.textContent =
                "Your sentence: " + correction.original;

            correctionCard.appendChild(original);
        }


        const corrected = document.createElement("p");

        corrected.className = "corrected-text";

        corrected.textContent =
            "Correct sentence: " + correction.corrected;

        correctionCard.appendChild(corrected);


        if (correction.explanation) {

            const explanation = document.createElement("p");

            explanation.className = "explanation-text";

            explanation.textContent =
                "Why? " + correction.explanation;

            correctionCard.appendChild(explanation);
        }

        message.appendChild(correctionCard);
    }


    // Vocabulary suggestion
    const vocabulary = data.vocabulary_suggestion;

    if (
        vocabulary &&
        typeof vocabulary === "object" &&
        typeof vocabulary.word === "string" &&
        vocabulary.word.trim()
    ) {

        const vocabularyCard = document.createElement("div");

        vocabularyCard.className =
            "learning-card vocabulary-card";

        const title = document.createElement("h6");

        title.textContent = "📚 New Vocabulary";

        vocabularyCard.appendChild(title);


        const word = document.createElement("p");

        word.className = "vocabulary-word";

        word.textContent = vocabulary.word;

        vocabularyCard.appendChild(word);


        if (vocabulary.meaning) {

            const meaning = document.createElement("p");

            meaning.textContent =
                "Meaning: " + vocabulary.meaning;

            vocabularyCard.appendChild(meaning);
        }


        if (vocabulary.example) {

            const example = document.createElement("p");

            example.textContent =
                "Example: " + vocabulary.example;

            vocabularyCard.appendChild(example);
        }

        message.appendChild(vocabularyCard);
    }


    // Encouragement
    if (data.encouragement) {

        const encouragement = createResponseElement(
            "learning-encouragement",
            "🌟 " + data.encouragement
        );

        if (encouragement) {
            message.appendChild(encouragement);
        }
    }


    // Follow-up question
    if (data.follow_up_question) {

        const questionCard = document.createElement("div");

        questionCard.className = "follow-up-card";

        const questionTitle = document.createElement("h6");

        questionTitle.textContent = "💬 Let's Continue";


        const questionText = document.createElement("p");

        questionText.textContent =
            data.follow_up_question;

        questionCard.appendChild(questionTitle);

        questionCard.appendChild(questionText);

        message.appendChild(questionCard);
    }


    // Add complete response
    chatBox.appendChild(message);

    chatBox.scrollTop = chatBox.scrollHeight;


    // Update learner level
    if (learnerLevel && data.level) {

        learnerLevel.textContent = data.level;
    }
}


// ==================================================
// 4. TEXT TO SPEECH
// ==================================================

function speakResponse(text) {

    if (!("speechSynthesis" in window)) {

        console.log("Text-to-Speech is not supported.");

        return;
    }

    if (!text || typeof text !== "string") {
        return;
    }

    window.speechSynthesis.cancel();

    const speech = new SpeechSynthesisUtterance(text);

    speech.lang = "en-US";

    speech.rate = 1;

    speech.pitch = 1;

    speech.volume = 1;


    speech.onstart = function () {

        isSpeaking = true;

        statusText.textContent = "🔊 AI is speaking...";
    };


    speech.onend = function () {

        isSpeaking = false;

        if (voiceMode) {

            statusText.textContent = "🎤 Listening again...";

            startListening();

        } else {

            statusText.textContent = "Click microphone to speak.";
        }
    };


    speech.onerror = function (event) {

        isSpeaking = false;

        console.error(
            "Text-to-Speech error:",
            event.error
        );

        if (voiceMode) {

            startListening();

        } else {

            statusText.textContent = "Speech finished.";
        }
    };


    window.speechSynthesis.speak(speech);
}


// ==================================================
// 5. SEND MESSAGE TO CENTRAL AI BRAIN
// ==================================================

async function sendMessage() {

    const message = messageInput.value.trim();

    if (!message || isProcessing) {
        return;
    }

    addMessage(message, "user");

    messageInput.value = "";

    isProcessing = true;

    sendButton.disabled = true;

    micButton.disabled = true;

    statusText.textContent = "🤖 LinguaAI is thinking...";


    try {

        const response = await fetch("/api/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })
        });


        const data = await response.json();

        // Debug information
        console.log("LinguaAI API Response:", data);

        console.log("AI Provider:", data.provider);


        // Handle API errors
        if (!response.ok) {

            console.error("AI API Error:", data);

            addMessage(
                data.error || "Sorry, something went wrong.",
                "assistant"
            );

            statusText.textContent =
                "AI service unavailable.";

            return;
        }


        // Ensure the response came from Groq
        if (data.provider !== "groq") {

            console.error(
                "Unexpected AI provider:",
                data.provider
            );

            addMessage(
                "The Groq AI provider could not be verified.",
                "assistant"
            );

            return;
        }


        // Display structured AI response
        displayAIResponse(data);


        // Preserve automatic speech
        speakResponse(data.response);

    } catch (error) {

        console.error("Chat error:", error);

        addMessage(
            "Unable to connect to the AI agent.",
            "assistant"
        );

        statusText.textContent =
            "Connection error.";

    } finally {

        isProcessing = false;

        sendButton.disabled = false;

        micButton.disabled = false;
    }
}


// ==================================================
// 6. START SPEECH RECOGNITION
// ==================================================

function startListening() {

    if (
        !recognition ||
        isListening ||
        isProcessing ||
        isSpeaking
    ) {
        return;
    }

    try {

        recognition.start();

    } catch (error) {

        console.error(
            "Recognition start error:",
            error
        );
    }
}


// ==================================================
// 7. STOP SPEECH RECOGNITION
// ==================================================

function stopListening() {

    if (recognition && isListening) {

        recognition.stop();
    }
}


// ==================================================
// 8. SETUP SPEECH TO TEXT
// ==================================================

function setupSpeechToText() {

    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;


    if (!SpeechRecognition) {

        micButton.disabled = true;

        voiceModeButton.disabled = true;

        statusText.textContent =
            "Speech recognition is not supported by this browser.";

        return;
    }


    recognition = new SpeechRecognition();

    recognition.lang = "en-US";

    recognition.continuous = false;

    recognition.interimResults = true;


    recognition.onstart = function () {

        isListening = true;

        micButton.classList.add("listening");

        statusText.textContent = "🎤 Listening...";
    };


    recognition.onresult = function (event) {

        let transcript = "";

        for (
            let i = event.resultIndex;
            i < event.results.length;
            i++
        ) {

            transcript += event.results[i][0].transcript;
        }

        messageInput.value = transcript.trim();
    };


    recognition.onerror = function (event) {

        console.error(
            "Speech recognition error:",
            event.error
        );

        isListening = false;

        micButton.classList.remove("listening");


        if (event.error === "not-allowed") {

            statusText.textContent =
                "Microphone permission was denied.";

            voiceMode = false;

            updateVoiceModeButton();

        } else if (event.error === "no-speech") {

            statusText.textContent = "No speech detected.";

            if (voiceMode) {
                setTimeout(startListening, 500);
            }

        } else {

            statusText.textContent =
                "Speech recognition error.";

            if (voiceMode) {
                setTimeout(startListening, 1000);
            }
        }
    };


    recognition.onend = function () {

        isListening = false;

        micButton.classList.remove("listening");

        const finalText = messageInput.value.trim();


        if (finalText) {

            statusText.textContent =
                "Speech captured. Sending...";

            sendMessage();

        } else if (!voiceMode) {

            statusText.textContent =
                "Click microphone to speak.";

        } else if (!isProcessing && !isSpeaking) {

            setTimeout(startListening, 500);
        }
    };
}


// ==================================================
// 9. VOICE MODE BUTTON
// ==================================================

function updateVoiceModeButton() {

    if (voiceMode) {

        voiceModeButton.textContent =
            "⏹️ Stop Voice Mode";

        voiceModeButton.classList.add("active");

    } else {

        voiceModeButton.textContent =
            "🎙️ Start Voice Mode";

        voiceModeButton.classList.remove("active");
    }
}


voiceModeButton.addEventListener("click", function () {

    if (voiceMode) {

        voiceMode = false;

        stopListening();

        if ("speechSynthesis" in window) {
            window.speechSynthesis.cancel();
        }

        isSpeaking = false;

        statusText.textContent = "Voice Mode stopped.";

        updateVoiceModeButton();

        return;
    }


    voiceMode = true;

    updateVoiceModeButton();

    statusText.textContent =
        "🎤 Voice Mode starting...";

    startListening();
});


// ==================================================
// 10. STOP SPEECH BUTTON
// ==================================================

stopSpeechButton.addEventListener("click", function () {

    if ("speechSynthesis" in window) {

        window.speechSynthesis.cancel();
    }

    isSpeaking = false;

    statusText.textContent =
        voiceMode ? "🎤 Listening..." : "Speech stopped.";

    if (voiceMode) {

        setTimeout(startListening, 300);
    }
});


// ==================================================
// 11. MICROPHONE BUTTON
// ==================================================

micButton.addEventListener("click", function () {

    if (!recognition) {
        return;
    }

    if (isListening) {

        stopListening();

        return;
    }

    if (isSpeaking) {

        window.speechSynthesis.cancel();

        isSpeaking = false;
    }

    messageInput.value = "";

    startListening();
});


// ==================================================
// 12. SEND BUTTON
// ==================================================

sendButton.addEventListener("click", sendMessage);


// ==================================================
// 13. ENTER KEY
// ==================================================

messageInput.addEventListener("keydown", function (event) {

    if (event.key === "Enter") {

        sendMessage();
    }
});


// ==================================================
// 14. INITIALIZE APPLICATION
// ==================================================

setupSpeechToText();

updateVoiceModeButton();
