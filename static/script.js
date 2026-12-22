
"use strict";

const $ = id => document.getElementById(id);
const all = selector => document.querySelectorAll(selector);

let data = null;
let mode = "free";
let timerReceived = performance.now();
let busy = false;
let checking = false;
let fileURL = "";
let noticeTimeout;
let currentPage = "dashboard";

const pageNames = {
    dashboard: "Your study space",
    timer: "Focus timer",
    planner: "Study planner",
    analytics: "Study analytics",
    techniques: "Learning techniques",
    history: "Session history",
    team: "Meet Our Team"
};

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, ch => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    }[ch]));
}

function shortTime(seconds) {
    const mins = Math.round(seconds / 60);
    if (mins === 0 && seconds > 0) return "<1m";
    return mins >= 60
        ? Math.floor(mins / 60) + "h " + mins % 60 + "m"
        : mins + "m";
}

function clockTime(seconds) {
    const n = Math.max(0, Math.floor(seconds));
    return [Math.floor(n / 3600), Math.floor(n / 60) % 60, n % 60]
        .map(x => String(x).padStart(2, "0"))
        .join(":");
}

function notice(message, error = false) {
    clearTimeout(noticeTimeout);
    $("notice").textContent = message;
    $("notice").classList.toggle("error", error);
    $("notice").hidden = false;
    noticeTimeout = setTimeout(() => $("notice").hidden = true, 6500);
}

function showPage(page) {
    if (!pageNames[page]) return;

    currentPage = page;

    all(".page").forEach(el => {
        el.hidden = el.id !== page;
    });

    all("[data-page]").forEach(el => {
        el.classList.toggle("active", el.dataset.page === page);
    });

    $("page-title").textContent = pageNames[page];
    window.scrollTo({ top: 0, behavior: "smooth" });
}

function applyData(result) {
    data = result;
    timerReceived = performance.now();
    render();
}

async function getData() {
    const response = await fetch("/api/dashboard", { cache: "no-store" });

    if (!response.ok) {
        throw Error("Could not load your saved data. Check the Python terminal.");
    }

    applyData(await response.json());
}

async function send(path, payload, message) {
    if (busy) return;

    busy = true;

    try {
        const response = await fetch("/api/" + path, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        let result;

        try {
            result = await response.json();
        } catch {
            throw Error("The server could not complete that action. Check the Python terminal.");
        }

        if (!response.ok) {
            throw Error(result.error || "Could not complete action.");
        }

        applyData(result);

        if (message) notice(message);

    } catch (error) {
        notice(error.message, true);
    } finally {
        busy = false;
    }
}

function timerAction(action, extra = {}, message = "") {
    return send("timer", { action, ...extra }, message);
}

function renderBars(target, values) {
    const max = Math.max(1, ...values.map(x => x.minutes));

    target.innerHTML = values.map(day => {
        const amount = day.minutes
            ? Math.max(5, day.minutes / max * 100)
            : 3;

        return '<div class="bar-col" title="' +
            escapeHTML(day.date + ": " + day.minutes + " minutes") +
            '"><div class="bar-space"><span>' +
            escapeHTML(Math.round(day.minutes * 10) / 10) +
            '</span><div class="bar-fill" style="height:' +
            amount + 'px"></div></div><span>' +
            escapeHTML(day.label) +
            '</span></div>';
    }).join("");
}

function horizontal(label, value, max, detail) {
    return '<div class="horizontal-bar"><span>' +
        escapeHTML(label) +
        '</span><div class="progress"><div style="width:' +
        Math.min(100, 100 * value / Math.max(1, max)) +
        '%"></div></div><strong>' +
        escapeHTML(detail) +
        '</strong></div>';
}

function renderTasks(target, tasks, removable) {
    if (!tasks.length) {
        target.innerHTML =
            '<div class="empty">No tasks yet. Add one in your planner.</div>';
        return;
    }

    target.innerHTML = tasks.map(task =>
        '<div class="task-row ' + (task.done ? 'done' : '') +
        '"><label><input type="checkbox" data-task-id="' +
        escapeHTML(task.id) +
        '"' + (task.done ? ' checked' : '') +
        '><span>' + escapeHTML(task.title) +
        '</span></label>' +
        (removable
            ? '<button class="icon-button" aria-label="Delete task" data-delete-task="' +
              escapeHTML(task.id) + '">×</button>'
            : '') +
        '</div>'
    ).join("");
}

function renderHistory() {
    if (!data) return;

    const query = $("history-search").value.trim().toLowerCase();

    const rows = data.sessions.filter(row =>
        (row.subject + " " + row.technique).toLowerCase().includes(query)
    ).slice().reverse();

    $("history-list").innerHTML = rows.length
        ? rows.map(row =>
            '<div class="history-row"><div><strong>' +
            escapeHTML(row.subject) +
            '</strong><p>' +
            escapeHTML(row.date + " · " + row.technique) +
            '</p><details><summary>Session details</summary><div>' +
            'Started: ' + escapeHTML(row.start_time) +
            ' · Ended: ' + escapeHTML(row.end_time) +
            '<br>Understanding: ' + escapeHTML(row.understanding) +
            '%<br>Distractions: ' +
            escapeHTML(Object.entries(row.distractions || {})
                .map(([name, count]) => name + ": " + count).join(", ")) +
            (row.material ? '<br>Material: ' + escapeHTML(row.material) : '') +
            (row.notes ? '<br>Reflection: ' + escapeHTML(row.notes) : '') +
            '</div></details></div><div class="history-stats"><strong>' +
            escapeHTML(clockTime(row.duration)) +
            '</strong><br><small>Focus ' +
            escapeHTML(row.focus) +
            '%</small></div><button class="icon-button danger" aria-label="Delete session" data-delete-session="' +
            escapeHTML(row.id) + '">×</button></div>'
        ).join("")
        : '<div class="empty">No matching sessions yet.</div>';

    $("export").disabled = data.sessions.length === 0;
}

function render() {
    const stats = data.stats;

    $("d-total").textContent = shortTime(stats.total);
    $("d-focus").textContent = stats.focus === null ? "—" : stats.focus + "%";
    $("d-count").textContent = stats.count;
    $("a-average").textContent = shortTime(stats.average);
    $("a-longest").textContent = shortTime(stats.longest);
    $("a-best").textContent = stats.best_subject || "—";

    renderBars($("d-week"), stats.week);
    renderBars($("a-week"), stats.week);

    const maxDistractions = Math.max(1, ...Object.values(stats.distractions));

    $("distraction-bars").innerHTML = Object.entries(stats.distractions)
        .map(([name, value]) =>
            horizontal(name, value, maxDistractions, value)
        ).join("");

    $("technique-bars").innerHTML = stats.techniques.length
        ? stats.techniques.map(item =>
            horizontal(
                item.name + " (" + item.count + ")",
                item.focus,
                100,
                item.focus + "%"
            )
        ).join("")
        : '<div class="empty">Try a study technique and save a session to compare your ratings.</div>';

    $("goal-progress").textContent = shortTime(stats.today);
    $("goal-target").textContent = " / " + data.goal + "m";

    const percent = Math.min(100, stats.today / (data.goal * 60) * 100);

    $("goal-bar").style.width = percent + "%";
    $("goal-message").textContent = percent >= 100
        ? "Goal reached! Take a break if you need one."
        : Math.floor(percent) + "% of your daily goal";

    if (document.activeElement !== $("goal-minutes")) {
        $("goal-minutes").value = data.goal;
    }

    $("tip-title").textContent = $("tech-tip-title").textContent =
        data.recommendation.title;

    $("tip").textContent = $("tech-tip").textContent =
        data.recommendation.tip;

    const completed = data.tasks.filter(task => task.done).length;

    $("dashboard-task-count").textContent =
        completed + " of " + data.tasks.length + " tasks complete";

    renderTasks($("tasks"), data.tasks, true);
    renderTasks($("dashboard-tasks"), data.tasks.slice(0, 3), false);

    const used = stats.techniques.length;

    const challenges = [
        ["First investigation", "Save one study session", stats.count >= 1],
        ["Study explorer", "Try two different techniques", used >= 2],
        ["Today's goal", "Reach your personal daily goal", percent >= 100]
    ];

    $("challenges").innerHTML = challenges.map(([title, description, done]) =>
        '<div class="challenge"><span class="metric-icon ' +
        (done ? 'green' : 'lavender') + '">' +
        (done ? '✓' : '✧') +
        '</span><div><strong>' + escapeHTML(title) +
        '</strong><small>' + escapeHTML(description) +
        '</small></div></div>'
    ).join("");

    renderHistory();
    renderTimer();
}

function renderTimer() {
    const timer = data.timer;
    const state = timer.state;

    $("timer-state").textContent = {
        idle: "Ready",
        running: "In progress",
        paused: "Paused",
        rating: "Reflection",
        done: "Break complete"
    }[state];

    $("setup").hidden = state !== "idle";
    $("active-timer").hidden = !["running", "paused"].includes(state);
    $("rating").hidden = state !== "rating";
    $("break-done").hidden = state !== "done";
    $("pause").hidden = state !== "running";
    $("resume").hidden = state !== "paused";

    $("active-subject").textContent = timer.subject || "";
    $("active-material").hidden = !fileURL || !timer.material;
    $("active-material").href = fileURL;

    $("timer-mode").textContent =
        timer.mode === "break" ? "BREAK" :
        timer.mode === "pomodoro" ? "POMODORO" :
        "ELAPSED TIME";

    $("timer-caption").textContent =
        state === "paused" ? "Paused — resume when ready" : timer.technique || "";

    $("finished-time").textContent =
        "Actual study time: " + clockTime(timer.seconds);

    all("[data-distraction]").forEach(button => {
        button.disabled = state !== "running" || timer.mode === "break";

        button.querySelector("strong").textContent =
            timer.distractions?.[button.dataset.distraction] || 0;
    });

    updateClock();
}

function updateClock() {
    if (!data) return;

    const timer = data.timer;
    let seconds = timer.seconds;

    if (timer.state === "running") {
        seconds += (performance.now() - timerReceived) / 1000;
    }

    const target = timer.target || 0;
    const remaining = Math.max(0, target - seconds);

    $("clock").textContent = clockTime(
        target ? Math.ceil(remaining) : seconds
    );

    $("dial").style.setProperty(
        "--angle",
        (target
            ? Math.min(1, seconds / target) * 360
            : seconds % 60 * 6) + "deg"
    );

    if (target && seconds >= target &&
        timer.state === "running" && !checking && !busy) {

        checking = true;

        getData()
            .catch(error => notice(error.message, true))
            .finally(() => checking = false);
    }
}

function chooseMode(value) {
    mode = value;

    all("[data-mode]").forEach(button => {
        button.classList.toggle("selected", button.dataset.mode === mode);
    });

    const onBreak = mode === "break";

    $("study-fields").hidden = onBreak;
    $("subject").required = !onBreak;
    $("minutes-field").hidden = mode === "free";
    $("minutes").required = mode !== "free";
    $("minutes").max = onBreak ? 60 : 120;
    $("minutes").value = onBreak ? 5 : 25;
}

function exportCSV() {
    if (!data?.sessions.length) return;

    const columns = [
        "subject", "date", "start_time", "end_time",
        "duration", "focus", "understanding", "technique", "notes"
    ];

    const cell = value => {
        let text = String(value ?? "");

        if (/^[=+\-@\t\r]/.test(text)) {
            text = "'" + text;
        }

        return '"' + text.replace(/"/g, '""') + '"';
    };

    const csv = [
        columns.join(","),
        ...data.sessions.map(row =>
            columns.map(key => cell(row[key])).join(",")
        )
    ].join("\r\n");

    const url = URL.createObjectURL(
        new Blob([csv], { type: "text/csv;charset=utf-8" })
    );

    const link = document.createElement("a");
    link.href = url;
    link.download = "focus_sessions.csv";
    link.click();

    setTimeout(() => URL.revokeObjectURL(url), 1000);
}

document.addEventListener("click", event => {
    const nav = event.target.closest("[data-page], [data-go]");

    if (nav) {
        showPage(nav.dataset.page || nav.dataset.go);
    }

    const modeButton = event.target.closest("[data-mode]");

    if (modeButton) {
        chooseMode(modeButton.dataset.mode);
    }

    const technique = event.target.closest("[data-technique]");

    if (technique) {
        chooseMode(
            technique.dataset.technique === "Pomodoro" ? "pomodoro" : "free"
        );

        $("technique").value = technique.dataset.technique;
        showPage("timer");
    }

    const distraction = event.target.closest("[data-distraction]");

    if (distraction && !distraction.disabled) {
        timerAction("distraction", {
            category: distraction.dataset.distraction
        });
    }

    const deleteTask = event.target.closest("[data-delete-task]");

    if (deleteTask && confirm("Delete this task?")) {
        send(
            "tasks",
            { action: "delete", id: deleteTask.dataset.deleteTask },
            "Task deleted."
        );
    }

    const deleteSession = event.target.closest("[data-delete-session]");

    if (deleteSession && confirm("Delete this saved session?")) {
        send(
            "history/delete",
            { id: deleteSession.dataset.deleteSession },
            "Session deleted."
        );
    }
});

document.addEventListener("change", event => {
    if (event.target.matches("[data-task-id]")) {
        send("tasks", {
            action: "toggle",
            id: event.target.dataset.taskId
        });
    }
});

$("start-form").addEventListener("submit", event => {
    event.preventDefault();

    timerAction("start", {
        mode,
        subject: $("subject").value,
        technique: $("technique").value,
        minutes: Number($("minutes").value),
        material: $("material").files[0]?.name || ""
    });
});

$("pause").onclick = () => timerAction("pause");
$("resume").onclick = () => timerAction("resume");
$("stop").onclick = () => timerAction("stop");

const discard = () => {
    if (confirm("Discard this unsaved session?")) {
        timerAction("discard");
    }
};

$("discard").onclick = discard;
$("discard-rating").onclick = discard;
$("new-after-break").onclick = () => timerAction("discard");

$("rating").addEventListener("submit", event => {
    event.preventDefault();

    timerAction(
        "save",
        {
            focus: Number($("focus").value),
            understanding: Number($("understanding").value),
            notes: $("notes").value
        },
        "Session saved! Your statistics are updated."
    ).then(() => {
        if (data?.timer.state === "idle") {
            $("notes").value = "";
            $("focus").value = $("understanding").value = "7";
            $("focus-value").textContent =
                $("understanding-value").textContent = "7 / 10";
        }
    });
});

["focus", "understanding"].forEach(id => {
    $(id).oninput = () => {
        $(id + "-value").textContent = $(id).value + " / 10";
    };
});

$("task-form").addEventListener("submit", event => {
    event.preventDefault();

    const title = $("task-title").value.trim();

    if (title) {
        send("tasks", { action: "add", title }, "Task added.")
            .then(() => {
                if (data?.tasks.some(item => item.title === title)) {
                    $("task-title").value = "";
                }
            });
    }
});

$("goal-form").addEventListener("submit", event => {
    event.preventDefault();

    send(
        "goal",
        { minutes: Number($("goal-minutes").value) },
        "Daily goal updated."
    );
});

$("history-search").oninput = renderHistory;
$("export").onclick = exportCSV;

$("material").onchange = () => {
    if (fileURL) URL.revokeObjectURL(fileURL);

    const file = $("material").files[0];

    fileURL = file ? URL.createObjectURL(file) : "";

    $("open-material").href = fileURL;
    $("open-material").hidden = !file;
};

$("theme-toggle").onclick = () => {
    const dark = document.body.classList.toggle("dark");

    $("theme-toggle").innerHTML =
        '<span>◐</span> ' + (dark ? "Light mode" : "Dark mode");

    try {
        localStorage.setItem("focus-theme", dark ? "dark" : "light");
    } catch {}
};

try {
    if (localStorage.getItem("focus-theme") === "dark") {
        document.body.classList.add("dark");
        $("theme-toggle").innerHTML = '<span>◐</span> Light mode';
    }
} catch {}

$("today-label").textContent = new Date().toLocaleDateString("en-US", {
    weekday: "long",
    month: "long",
    day: "numeric"
});

chooseMode("free");
getData().catch(error => notice(error.message, true));

setInterval(updateClock, 250);
