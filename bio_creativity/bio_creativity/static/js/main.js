window.startCountdown = function (seconds) {
    window.resetTimer();
    window.secondsRemaining = seconds;
    window.initialSeconds = seconds;

    function formatTime(s) {
        const m = Math.floor(s / 60);
        const sec = s % 60;
        return `${m}:${sec.toString().padStart(2, '0')}`;
    }

    function updateTimer() {
        const timerElement = document.getElementById("countdown-timer");

        if (!timerElement) {
            window.resetTimer();
            return;
        }

        timerElement.textContent = `⏳ ${formatTime(window.secondsRemaining)}`;

        if (window.secondsRemaining <= 30) {
            timerElement.classList.remove("bg-dark");
            timerElement.classList.add("bg-danger");
        }

        if (window.secondsRemaining <= 0) {
            window.resetTimer();
            const btn = document.getElementById("next_button");
            if (btn) {
                btn.click();
            }
            return;
        }

        window.secondsRemaining--;
    }

    window.countdownInterval = setInterval(updateTimer, 1000);
    updateTimer();
};

window.resetTimer = function () {
    if (window.countdownInterval) {
        clearInterval(window.countdownInterval);
        window.countdownInterval = null;
    }
    window.secondsRemaining = 0;
    window.initialSeconds = 0;
};

document.addEventListener('DOMContentLoaded', function () {
    document.body.addEventListener('click', function (e) {
        if (e.target && e.target.id === 'next_button') {
            window.resetTimer();
        }
    });
});

window.checkTimerStatus = function () {
    const timerElement = document.getElementById("countdown-timer");

    if (!timerElement) {
        return;
    }

    if (!window.countdownInterval) {
        // Erst data-Attribut prüfen
        const dataTime = parseInt(timerElement.dataset.timerSeconds, 10);
        if (dataTime && dataTime > 0) {
            window.startCountdown(dataTime);
            return;
        }

        // Fallback: Zeit aus Text lesen
        const match = timerElement.textContent.match(/(\d+):(\d+)/);
        if (match) {
            const displayedTime = parseInt(match[1], 10) * 60 + parseInt(match[2], 10);
            window.startCountdown(displayedTime);
        } else if (window.secondsRemaining > 0) {
            window.startCountdown(window.secondsRemaining);
        }
    }
};