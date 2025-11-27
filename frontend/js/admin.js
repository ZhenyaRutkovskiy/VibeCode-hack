document.addEventListener("DOMContentLoaded", () => {
    const API_BASE = window.API_BASE || "http://localhost:5000";
    const fileInput = document.getElementById("tasks-file");
    const uploadBtn = document.getElementById("upload-btn");
    const previewBtn = document.getElementById("preview-btn");
    const clearBtn = document.getElementById("clear-btn");
    const tasksPreview = document.getElementById("tasks-preview");

    const saveParamsBtn = document.getElementById("save-params");
    const loadParamsBtn = document.getElementById("load-params");
    const paramCount = document.getElementById("param-count");
    const paramTime = document.getElementById("param-time");
    const paramLevel = document.getElementById("param-level");

    const fetchResultsBtn = document.getElementById("fetch-results");
    const resultsTable = document.getElementById("results-table");
    const resultsSource = document.getElementById("results-source");
    const exportJsonBtn = document.getElementById("export-json");
    const exportPdfBtn = document.getElementById("export-pdf");
    const exportCsvBtn = document.getElementById("export-csv");
    const getServerTasksBtn = document.getElementById("get-server-tasks");
    const tasksTable = document.getElementById("tasks-table");

    const filterCandidate = document.getElementById("filter-candidate");
    const filterTask = document.getElementById("filter-task");
    const filterDateFrom = document.getElementById("filter-date-from");
    const filterDateTo = document.getElementById("filter-date-to");
    const filterApply = document.getElementById("filter-apply");
    const filterClear = document.getElementById("filter-clear");
    const resultsPager = document.getElementById("results-table-pager");
    const pageFirstBtn = document.getElementById("page-first");
    const pagePrevBtn = document.getElementById("page-prev");
    const pageNextBtn = document.getElementById("page-next");
    const pageLastBtn = document.getElementById("page-last");
    const resultsPagerText = document.getElementById("results-pager-text");

    let tasks = null;
    let lastResults = [];
    let filteredResults = [];
    const PAGE_SIZE = 10;
    let currentPage = 1;
    let adminLogged = !!localStorage.getItem("admin_token");

    const adminUsernameInput = document.getElementById("admin-username-input");
    const adminPasswordInput = document.getElementById("admin-password-input");
    const adminLoginBtn = document.getElementById("admin-login");
    const adminLogoutBtn = document.getElementById("admin-logout");
    const adminStatus = document.getElementById("admin-status");
    const adminCheckBtn = document.getElementById("admin-check-token");

    function updateAuthUI() {
        if (adminLogged) {
            if (adminUsernameInput) adminUsernameInput.value = "";
            if (adminPasswordInput) adminPasswordInput.value = "";
            adminLoginBtn.style.display = "none";
            adminLogoutBtn.style.display = "";
            adminStatus.style.display = "";
            adminStatus.className = "status-indicator status-online";
            adminStatus.textContent = "Авторизован";
            const main = document.getElementById("admin-main");
            if (main) main.style.display = "";
        } else {
            if (adminUsernameInput) adminUsernameInput.value = "";
            if (adminPasswordInput) adminPasswordInput.value = "";
            adminLoginBtn.style.display = "";
            adminLogoutBtn.style.display = "none";
            adminStatus.style.display = "";
            adminStatus.className = "status-indicator status-offline";
            adminStatus.textContent = "Не авторизован";
            const main = document.getElementById("admin-main");
            if (main) main.style.display = "none";
        }
    }

    function normalizeTask(raw) {
        if (!raw || typeof raw !== "object") return null;

        // Исправляем преобразование тестов
        const visible_tests = Array.isArray(raw.visible_tests)
            ? raw.visible_tests.map((test, i) => ({
                id: `t${i + 1}`,
                input: String(test.input || ""),
                expected: String(test.expected || "")
            }))
            : [];

        const hidden_tests = Array.isArray(raw.hidden_tests)
            ? raw.hidden_tests.map((test, i) => ({
                id: `h${i + 1}`,
                input: String(test.input || ""),
                expected: String(test.expected || "")
            }))
            : [];

        return {
            id: String(raw.id || raw.title || `task-${Math.random().toString(36).slice(2, 9)}`),
            title: raw.title || "Без названия",
            description: raw.description || "",
            level: raw.level || "medium",
            category: raw.category || "algorithms",
            time_limit_seconds: Number(raw.time_limit_seconds || 1),
            memory_limit_mb: Number(raw.memory_limit_mb || 64),
            checker_type: raw.checker_type || "custom",
            stack: Array.isArray(raw.stack) ? raw.stack : ["python"],
            visible_tests: visible_tests,
            hidden_tests: hidden_tests,
            solution_code: raw.solution_code || ""
        };
    }

    updateAuthUI();

    adminLoginBtn.addEventListener("click", async () => {
        const username = adminUsernameInput ? adminUsernameInput.value.trim() : "";
        const pwd = adminPasswordInput ? adminPasswordInput.value.trim() : "";
        if (!username || !pwd) return alert("Введите имя пользователя и пароль.");
        try {
            adminLoginBtn.disabled = true;
            const original = adminLoginBtn.innerHTML;
            adminLoginBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Вход...';

            const resp = await fetch(API_BASE + "/api/admin/login", {
                method: "POST",
                credentials: "include",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({username: username, password: pwd}),
            });

            if (!resp.ok) {
                const txt = await resp.text().catch(() => resp.statusText || "");
                throw new Error("Login failed: " + resp.status + " " + txt);
            }

            const data = await resp.json();
            if (!data.token) {
                throw new Error("Login successful, but no token received.");
            }
            localStorage.setItem("admin_token", data.token || "admin-token-12345");
            adminLogged = true;
            updateAuthUI();
            alert("Успешный вход. Токен сохранён.");
        } catch (e) {
            console.error("Login error", e);
            alert("Ошибка входа: " + (e.message || e));
        } finally {
            adminLoginBtn.disabled = false;
            adminLoginBtn.innerHTML = ' <i class="fas fa-sign-in-alt"></i> Войти';
            if (adminPasswordInput) adminPasswordInput.value = "";
        }
    });

    if (adminCheckBtn) {
        adminCheckBtn.addEventListener("click", async () => {
            if (!adminLogged) return alert("Сначала войдите в систему.");
            try {
                adminCheckBtn.disabled = true;
                const original = adminCheckBtn.innerHTML;
                adminCheckBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Проверка...';
                const resp = await authFetch("/api/admin/tasks");
                const data = await resp.json();
                const count = Array.isArray(data) ? data.length : "unknown";
                alert("Сессия валидна. На сервере найдено задач: " + count);
                if (Array.isArray(data)) {
                    tasks = data;
                    localStorage.setItem("admin_tasks", JSON.stringify(tasks));
                    showPreview();
                    renderTasksTable(data);
                }
                adminCheckBtn.innerHTML = original;
            } catch (e) {
                console.error("check session error", e);
                if (e.message && e.message.startsWith("Server error")) {
                    alert("Ошибка сервера при проверке сессии: " + e.message);
                }
            } finally {
                adminCheckBtn.disabled = false;
            }
        });
    }

    adminLogoutBtn.addEventListener("click", async () => {
        if (!confirm("Выйти из админ-панели?")) return;
        try {
            await authFetch("/api/admin/logout", {method: "POST"});
        } catch (e) {
            console.warn("Logout request failed", e);
        }
        adminLogged = false;
        localStorage.removeItem("admin_token");
        updateAuthUI();
        alert("Вы успешно вышли.");
    });

    const savedParams = localStorage.getItem("admin_params");
    if (savedParams) {
        try {
            const p = JSON.parse(savedParams);
            paramCount.value = p.count || paramCount.value;
            paramTime.value = p.time || paramTime.value;
            paramLevel.value = p.level || paramLevel.value;
        } catch (e) {
            console.warn("Invalid saved params", e);
        }
    }

    const savedTasks = localStorage.getItem("admin_tasks");
    if (savedTasks) {
        try {
            const parsed = JSON.parse(savedTasks);
            const arr = Array.isArray(parsed) ? parsed : [parsed];
            tasks = arr.map(normalizeTask).filter((x) => x);
        } catch (e) {
            console.warn("Invalid saved tasks", e);
            tasks = null;
        }
    }

    function showPreview() {
        if (!tasks || !Array.isArray(tasks)) {
            tasksPreview.style.display = "none";
            tasksPreview.innerHTML = "";
            return;
        }

        tasksPreview.style.display = "block";
        tasksPreview.innerHTML = "";

        tasks.forEach((t) => {
            const node = document.createElement("div");
            node.style.marginBottom = "1rem";
            const stackStr = Array.isArray(t.stack)
                ? t.stack.join(", ")
                : t.stack || "";
            node.innerHTML = `<strong>${escapeHtml(t.id || t.title || "no-id")}</strong>
                <div style="margin-top:6px; color:var(--text-light);">${escapeHtml(t.title || "")}</div>
                <div style="margin-top:6px; font-family:monospace; font-size:13px;">${escapeHtml((t.description || "").slice(0, 300))}${(t.description || "").length > 300 ? "..." : ""}</div>
                <div style="margin-top:6px; font-size:12px; color:var(--text-light);">Time: ${escapeHtml(String(t.time_limit_seconds || t.time_limit || 1))}s · Memory: ${escapeHtml(String(t.memory_limit_mb || t.memory_limit || 64))}MB · Stack: ${escapeHtml(stackStr)}</div>`;
            tasksPreview.appendChild(node);
        });
    }

    uploadBtn.addEventListener("click", () => {
        if (!fileInput.files || fileInput.files.length === 0)
            return alert("Выберите файл JSON с задачами.");
        const f = fileInput.files[0];
        const reader = new FileReader();
        reader.onload = () => {
            try {
                const parsed = JSON.parse(reader.result);
                const arr = Array.isArray(parsed) ? parsed : [parsed];
                const normalized = arr.map(normalizeTask).filter((x) => x);
                if (!normalized.length)
                    return alert("Файл не содержит корректных задач.");
                tasks = normalized;
                localStorage.setItem("admin_tasks", JSON.stringify(tasks));
                showPreview();
                alert("Банк задач загружен и сохранён локально (localStorage).");

                // Отладочная информация
                console.log("=== ОТПРАВЛЯЕМЫЕ ДАННЫЕ ===");
                console.log(JSON.stringify(normalized, null, 2));
                console.log("=== КОНЕЦ ДАННЫХ ===");

                if (adminLogged) {
                    authFetch("/api/admin/tasks", {
                        method: "POST",
                        headers: {"Content-Type": "application/json"},
                        body: JSON.stringify(normalized),
                    })
                        .then((r) => {
                            if (!r.ok) {
                                throw new Error(`HTTP error! status: ${r.status}`);
                            }
                            return r.json();
                        })
                        .then((res) => {
                            console.log("server upload", res);
                            alert("✅ Задача успешно загружена в БД!");
                            getServerTasksBtn.click();
                        })
                        .catch((err) => {
                            console.warn("error uploading to server", err);
                            alert("❌ Ошибка загрузки на сервер: " + err.message);
                        });
                }
            } catch (e) {
                console.error(e);
                alert("Ошибка при чтении JSON: " + e.message);
            }
        };
        reader.readAsText(f, "utf-8");
    });

    previewBtn.addEventListener("click", () => {
        if (!tasks) return alert("Банк задач не загружен.");
        showPreview();
    });

    clearBtn.addEventListener("click", () => {
        if (confirm("Очистить загруженный банк задач? Это удалит данные из localStorage.")) {
            tasks = null;
            localStorage.removeItem("admin_tasks");
            tasksPreview.style.display = "none";
            tasksPreview.innerHTML = "";
        }
    });

    saveParamsBtn.addEventListener("click", () => {
        const p = {
            count: Number(paramCount.value),
            time: Number(paramTime.value),
            level: paramLevel.value,
        };
        localStorage.setItem("admin_params", JSON.stringify(p));
        alert("Параметры сохранены.");
    });

    loadParamsBtn.addEventListener("click", () => {
        const p = localStorage.getItem("admin_params");
        if (!p) return alert("Параметры не сохранены.");
        const parsed = JSON.parse(p);
        paramCount.value = parsed.count || paramCount.value;
        paramTime.value = parsed.time || paramTime.value;
        paramLevel.value = parsed.level || paramLevel.value;
        alert("Параметры загружены.");
    });

    fetchResultsBtn.addEventListener("click", async () => {
        resultsTable.innerHTML = '<div class="loading">Загрузка...</div>';
        const src = resultsSource.value;
        try {
            if (src === "mock") {
                lastResults = generateMockResults(tasks);
            } else if (src === "backend") {
                if (adminLogged) {
                    const resp = await authFetch("/api/admin/results");
                    lastResults = await resp.json();
                } else {
                    lastResults = await fetchBackendResults(tasks);
                }
                filteredResults = lastResults.slice();
                currentPage = 1;
            }
            renderResults(lastResults);
        } catch (e) {
            console.error(e);
            resultsTable.innerHTML = `<div style="color:var(--danger)">Ошибка при получении результатов: ${escapeHtml(e.message || e)}</div>`;
        }
    });

    exportJsonBtn.addEventListener("click", () => {
        if (!lastResults || lastResults.length === 0)
            return alert('Нет результатов для экспорта. Сначала нажмите "Обновить".');
        const blob = new Blob([JSON.stringify(lastResults, null, 2)], {
            type: "application/json",
        });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `vibejam-results-${new Date().toISOString().split("T")[0]}.json`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);
    });

    if (exportCsvBtn) {
        exportCsvBtn.addEventListener("click", () => {
            if (!lastResults || lastResults.length === 0)
                return alert('Нет результатов для экспорта. Сначала нажмите "Обновить".');
            const rows = [];
            const headers = [
                "candidate",
                "task_id",
                "total_passed",
                "total_tests",
                "interviewer_comment",
                "timestamp",
                "task_title",
            ];
            rows.push(headers.join(","));
            for (const r of lastResults) {
                const taskTitle = (r.raw && r.raw.task && (r.raw.task.title || r.raw.task.id)) || "";
                const cols = [
                    r.candidate || "",
                    r.task_id || "",
                    String(r.total_passed || 0),
                    String(r.total_tests || 0),
                    r.interviewer_comment || "",
                    r.timestamp || "",
                    taskTitle,
                ];
                const line = cols.map((v) => '"' + String(v).replace(/"/g, '""') + '"').join(",");
                rows.push(line);
            }
            const csv = rows.join("\n");
            const blob = new Blob([csv], {type: "text/csv;charset=utf-8;"});
            const url = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = `vibejam-results-${new Date().toISOString().split("T")[0]}.csv`;
            document.body.appendChild(a);
            a.click();
            a.remove();
            URL.revokeObjectURL(url);
        });
    }

    exportPdfBtn.addEventListener("click", () => {
        if (!lastResults || lastResults.length === 0)
            return alert("Нет результатов для экспорта.");
        const container = document.createElement("div");
        container.id = "report-content";
        container.style.padding = "20px";
        container.style.fontFamily = "Arial, sans-serif";
        container.innerHTML = `<h1>VibeJam — Отчёт</h1><p>Дата: ${new Date().toLocaleString()}</p>`;
        lastResults.forEach((r) => {
            const section = document.createElement("div");
            section.style.marginTop = "12px";
            section.innerHTML = `<h3>${escapeHtml(r.candidate || "Candidate")}</h3>
                <div><strong>Task:</strong> ${escapeHtml(r.task_id || "")}</div>
                <div><strong>Score:</strong> ${escapeHtml(r.total_passed + "/" + r.total_tests)}</div>
                <div><strong>Comment:</strong> ${escapeHtml(r.interviewer_comment || "")}</div>
                <div style="margin-top:6px; font-size:12px; color:#666">${escapeHtml(r.timestamp || "")}</div>`;
            container.appendChild(section);
        });

        const opt = {
            margin: 10,
            filename: `vibejam-results-${new Date().toISOString().split("T")[0]}.pdf`,
            image: {type: "jpeg", quality: 0.98},
            html2canvas: {scale: 2, useCORS: true},
            jsPDF: {unit: "mm", format: "a4", orientation: "portrait"},
        };

        html2pdf().set(opt).from(container).save();
    });

    function generateMockResults(tasksList) {
        const results = [];
        const sampleCandidates = [
            "Анна Иванова",
            "Иван Петров",
            "Екатерина Смирнова",
        ];
        const usedTasks = Array.isArray(tasksList) && tasksList.length ? tasksList : [{id: "task-1", title: "sample"}];

        for (let c of sampleCandidates) {
            for (let t of usedTasks.slice(0, Math.max(1, Number(paramCount.value || 1)))) {
                const total_tests = (t.visible_tests || []).length + (t.hidden_tests || []).length || 2;
                const passed = Math.floor(Math.random() * (total_tests + 1));
                results.push({
                    candidate: c,
                    task_id: t.id || t.title || "no-id",
                    total_passed: passed,
                    total_tests: total_tests,
                    interviewer_comment: "Mock-анализ: проверьте стиль и граничные случаи.",
                    timestamp: new Date().toISOString(),
                    raw: {task: t},
                });
            }
        }
        return results;
    }

    async function fetchBackendResults(tasksList) {
        const results = [];
        const candidates = ["Кандидат A", "Кандидат B"];
        const usedTasks = Array.isArray(tasksList) && tasksList.length ? tasksList : [{id: "task-1"}];

        for (let c of candidates) {
            for (let t of usedTasks.slice(0, Number(paramCount.value || 1))) {
                let taskDetail = t;
                try {
                    const resp = await authFetch(`/api/task/${encodeURIComponent(t.id)}`);
                    if (resp.ok) taskDetail = await resp.json();
                } catch (e) {}
                const total_tests = (taskDetail.visible_tests || []).length + (taskDetail.hidden_tests || []).length || 2;
                const passed = Math.floor(Math.random() * (total_tests + 1));
                results.push({
                    candidate: c,
                    task_id: t.id || t.title || "no-id",
                    total_passed: passed,
                    total_tests: total_tests,
                    interviewer_comment: "Сгенерировано через admin (backend-режим).",
                    timestamp: new Date().toISOString(),
                    raw: {task: taskDetail},
                });
            }
        }
        return results;
    }

    if (getServerTasksBtn) {
        getServerTasksBtn.addEventListener("click", async () => {
            try {
                getServerTasksBtn.disabled = true;
                getServerTasksBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Получение...';

                const resp = await authFetch("/api/admin/tasks");

                if (!resp.ok) throw new Error(`HTTP error! status: ${resp.status}`);

                const data = await resp.json();
                console.log("Данные с сервера:", data);

                if (data.tasks && Array.isArray(data.tasks)) {
                    tasks = data.tasks;
                    localStorage.setItem("admin_tasks", JSON.stringify(tasks));
                    showPreview();
                    renderTasksTable(data.tasks);
                    alert(`✅ Загружено ${data.tasks.length} задач!`);
                }

            } catch (e) {
                alert("Ошибка: " + e.message);
            } finally {
                getServerTasksBtn.disabled = false;
                getServerTasksBtn.innerHTML = '<i class="fas fa-download"></i> Получить задачи с сервера';
            }
        });
    }

    function renderTasksTable(arr) {
        if (!arr || arr.length === 0) {
            tasksTable.style.display = "none";
            tasksTable.innerHTML = "";
            return;
        }
        tasksTable.style.display = "block";
        const table = document.createElement("table");
        table.className = "data-table";
        table.style.width = "100%";
        table.style.borderCollapse = "collapse";
        table.innerHTML = `<thead><tr style="background:var(--secondary)">
            <th style="padding:8px; text-align:left; border-bottom:1px solid var(--border);">ID</th>
            <th style="padding:8px; text-align:left; border-bottom:1px solid var(--border);">Title</th>
            <th style="padding:8px; text-align:left; border-bottom:1px solid var(--border);">Visible tests</th>
            <th style="padding:8px; text-align:left; border-bottom:1px solid var(--border);">Hidden tests</th>
            <th style="padding:8px; text-align:left; border-bottom:1px solid var(--border);">Time (s)</th>
            <th style="padding:8px; text-align:left; border-bottom:1px solid var(--border);">Memory (MB)</th>
            <th style="padding:8px; text-align:left; border-bottom:1px solid var(--border);">Stack</th>
        </tr></thead>`;
        const body = document.createElement("tbody");
        arr.forEach((t) => {
            const tr = document.createElement("tr");
            tr.innerHTML = `<td style="padding:8px; border-bottom:1px solid var(--border); font-family:monospace;">${escapeHtml(t.id || "")}</td>
                <td style="padding:8px; border-bottom:1px solid var(--border);">${escapeHtml(t.title || "")}<div style="font-size:12px; color:var(--text-light);">${escapeHtml((t.description || "").slice(0, 200))}${(t.description || "").length > 200 ? "..." : ""}</div></td>
                <td style="padding:8px; border-bottom:1px solid var(--border);">${(t.visible_tests || []).length}</td>
                <td style="padding:8px; border-bottom:1px solid var(--border);">${(t.hidden_tests || []).length}</td>
                <td style="padding:8px; border-bottom:1px solid var(--border);">${escapeHtml(String(t.time_limit_seconds || t.time_limit || ""))}</td>
                <td style="padding:8px; border-bottom:1px solid var(--border);">${escapeHtml(String(t.memory_limit_mb || t.memory_limit || ""))}</td>
                <td style="padding:8px; border-bottom:1px solid var(--border);">${escapeHtml((Array.isArray(t.stack) ? t.stack.join(", ") : t.stack || "").toString())}</td>`;
            body.appendChild(tr);
        });
        table.appendChild(body);
        tasksTable.innerHTML = "";
        tasksTable.appendChild(table);
    }

    // filtering results
    if (filterApply) {
        filterApply.addEventListener("click", () => {
            applyFilters();
        });
    }
    if (filterClear) {
        filterClear.addEventListener("click", () => {
            filterCandidate.value = "";
            filterTask.value = "";
            filterDateFrom.value = "";
            filterDateTo.value = "";
            filteredResults = lastResults.slice();
            currentPage = 1;
            renderResultsPage();
        });
    }

    function applyFilters() {
        const cand = (filterCandidate.value || "").toLowerCase();
        const taskq = (filterTask.value || "").toLowerCase();
        const from = filterDateFrom.value ? new Date(filterDateFrom.value) : null;
        const to = filterDateTo.value ? new Date(filterDateTo.value) : null;

        filteredResults = (lastResults || []).filter((r) => {
            let ok = true;
            if (cand)
                ok = ok && String(r.candidate || "").toLowerCase().includes(cand);
            if (taskq)
                ok = ok && (String(r.task_id || "").toLowerCase().includes(taskq) ||
                    String((r.raw && r.raw.task && r.raw.task.title) || "").toLowerCase().includes(taskq));
            if (from || to) {
                const dt = r.timestamp ? new Date(r.timestamp) : null;
                if (from && dt) ok = ok && dt >= from;
                if (to && dt)
                    ok = ok && dt <= new Date(to.getTime() + 24 * 60 * 60 * 1000 - 1);
            }
            return ok;
        });
        currentPage = 1;
        renderResultsPage();
    }

    function renderResultsPage() {
        const start = (currentPage - 1) * PAGE_SIZE;
        const pageItems = (filteredResults || []).slice(start, start + PAGE_SIZE);
        renderResults(pageItems);
        // pager
        const total = (filteredResults || []).length;
        const pages = Math.max(1, Math.ceil(total / PAGE_SIZE));
        const from = total === 0 ? 0 : start + 1;
        const to = Math.min(start + PAGE_SIZE, total);
        if (resultsPagerText)
            resultsPagerText.innerHTML = `Показано ${from}-${to} из ${total} (страница ${currentPage}/${pages})`;

        // update buttons state
        const disableFirstPrev = currentPage <= 1;
        const disableNextLast = currentPage >= pages;
        if (pageFirstBtn) pageFirstBtn.disabled = disableFirstPrev;
        if (pagePrevBtn) pagePrevBtn.disabled = disableFirstPrev;
        if (pageNextBtn) pageNextBtn.disabled = disableNextLast;
        if (pageLastBtn) pageLastBtn.disabled = disableNextLast;
    }

    function goToPage(page) {
        const total = (filteredResults || []).length;
        const pages = Math.max(1, Math.ceil(total / PAGE_SIZE));
        const p = Math.max(1, Math.min(pages, page));
        if (p === currentPage) return;
        currentPage = p;
        renderResultsPage();
    }

    if (pageFirstBtn) pageFirstBtn.addEventListener("click", () => goToPage(1));
    if (pagePrevBtn) pagePrevBtn.addEventListener("click", () => goToPage(currentPage - 1));
    if (pageNextBtn) pageNextBtn.addEventListener("click", () => goToPage(currentPage + 1));
    if (pageLastBtn) pageLastBtn.addEventListener("click", () => {
        const total = (filteredResults || []).length;
        const pages = Math.max(1, Math.ceil(total / PAGE_SIZE));
        goToPage(pages);
    });

    function renderResults(list) {
        if (!list || list.length === 0) {
            resultsTable.innerHTML = "<div>Нет результатов.</div>";
            return;
        }
        const wrap = document.createElement("div");
        wrap.style.display = "grid";
        wrap.style.gap = "10px";

        list.forEach((r) => {
            const row = document.createElement("div");
            row.className = "test-result";
            row.style.display = "flex";
            row.style.justifyContent = "space-between";
            row.style.alignItems = "center";
            row.innerHTML = `<div>
                    <div style="font-weight:700">${escapeHtml(r.candidate)}</div>
                    <div style="color:var(--text-light); font-size:13px;">Task: ${escapeHtml(r.task_id)}</div>
                    <div style="color:var(--text-light); font-size:13px; margin-top:6px;">${escapeHtml(r.interviewer_comment || "")}</div>
                </div>
                <div style="text-align:right">
                    <div style="font-weight:800; font-family:monospace;">${r.total_passed}/${r.total_tests}</div>
                    <div style="font-size:12px; color:var(--text-light); margin-top:6px;">${new Date(r.timestamp).toLocaleString()}</div>
                </div>`;
            wrap.appendChild(row);
        });

        resultsTable.innerHTML = "";
        resultsTable.appendChild(wrap);
    }

    function escapeHtml(str) {
        if (!str && str !== 0) return "";
        return String(str)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }

    async function authFetch(url, options = {}) {
        const token = localStorage.getItem("admin_token");

        const config = {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers,
            }
        };

        // Добавляем токен если есть
        if (token) {
            config.headers['Authorization'] = `Bearer ${token}`;
        }

        const target = url.startsWith('/') ? API_BASE + url : url;
        const response = await fetch(target, config);

        if (response.status === 401) {
            alert("Ошибка авторизации: неверная или просроченная сессия. Вы будете выведены.");
            adminLogged = false;
            localStorage.removeItem("admin_token");
            updateAuthUI();
            throw new Error("Unauthorized");
        }

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return response;
    }
});