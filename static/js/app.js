/* Client-side interactivity for AI Career Guidance System */
(function () {
  "use strict";

  const STORAGE_KEY = "career_guidance_progress_v1";

  function readProgress() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : {};
    } catch (_err) {
      return {};
    }
  }

  function writeProgress(data) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
    } catch (_err) {
      // Ignore storage quota or privacy-mode errors gracefully
    }
  }

  /* 1. Mobile navigation toggle */
  const navToggle = document.getElementById("nav-toggle");
  const primaryNav = document.getElementById("primary-nav");
  if (navToggle && primaryNav) {
    navToggle.addEventListener("click", () => {
      const isOpen = primaryNav.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", String(isOpen));
    });
  }

  /* 2. Assessment form: pill toggling, counters, sample profiles & validation */
  const assessmentForm = document.getElementById("assessment-form");
  if (assessmentForm) {
    const interestsCounter = document.getElementById("interests-count");
    const skillsCounter = document.getElementById("skills-count");
    const errorBox = document.getElementById("form-error-inline");

    function syncPillState(input) {
      const pill = input.closest(".choice-pill");
      if (!pill) return;
      pill.classList.toggle("selected", input.checked);
      const dot = pill.querySelector(".check-dot");
      if (dot) dot.textContent = input.checked ? "✓" : "";
    }

    function syncModeCards() {
      assessmentForm.querySelectorAll(".mode-card input[type='radio']").forEach((radio) => {
        const card = radio.closest(".mode-card");
        if (card) card.classList.toggle("selected", radio.checked);
      });
    }

    function updateCounters() {
      const iCount = assessmentForm.querySelectorAll("input[name='interests']:checked").length;
      const sCount = assessmentForm.querySelectorAll("input[name='skills']:checked").length;
      if (interestsCounter) interestsCounter.textContent = `${iCount} selected`;
      if (skillsCounter) skillsCounter.textContent = `${sCount} selected`;
    }

    assessmentForm.querySelectorAll(".choice-pill input[type='checkbox']").forEach((input) => {
      syncPillState(input);
      input.addEventListener("change", () => {
        syncPillState(input);
        updateCounters();
        if (errorBox) errorBox.style.display = "none";
      });
    });

    assessmentForm.querySelectorAll(".mode-card input[type='radio']").forEach((radio) => {
      radio.addEventListener("change", syncModeCards);
    });

    document.querySelectorAll(".sample-profile-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        try {
          const sample = JSON.parse(btn.dataset.sample || "{}");
          const nameInput = document.getElementById("name");
          const eduSelect = document.getElementById("education");
          const styleSelect = document.getElementById("work_style");
          if (nameInput && sample.name) nameInput.value = sample.name;
          if (eduSelect && sample.education) eduSelect.value = sample.education;
          if (styleSelect) styleSelect.value = sample.work_style || "";

          assessmentForm.querySelectorAll("input[name='interests']").forEach((cb) => {
            cb.checked = Array.isArray(sample.interests) && sample.interests.includes(cb.value);
            syncPillState(cb);
          });
          assessmentForm.querySelectorAll("input[name='skills']").forEach((cb) => {
            cb.checked = Array.isArray(sample.skills) && sample.skills.includes(cb.value);
            syncPillState(cb);
          });
          updateCounters();
          if (errorBox) errorBox.style.display = "none";
        } catch (_err) {
          // Ignore malformed sample JSON
        }
      });
    });

    const clearBtn = document.getElementById("clear-assessment-btn");
    if (clearBtn) {
      clearBtn.addEventListener("click", () => {
        assessmentForm.reset();
        assessmentForm.querySelectorAll(".choice-pill input[type='checkbox']").forEach((cb) => {
          cb.checked = false;
          syncPillState(cb);
        });
        syncModeCards();
        updateCounters();
        if (errorBox) errorBox.style.display = "none";
      });
    }

    assessmentForm.addEventListener("submit", (event) => {
      const eduSelect = document.getElementById("education");
      const iCount = assessmentForm.querySelectorAll("input[name='interests']:checked").length;
      const sCount = assessmentForm.querySelectorAll("input[name='skills']:checked").length;

      if (eduSelect && !eduSelect.value) {
        event.preventDefault();
        if (errorBox) {
          errorBox.textContent = "Please choose your current education level before continuing.";
          errorBox.style.display = "block";
        }
        eduSelect.focus();
        return;
      }

      if (iCount === 0 && sCount === 0) {
        event.preventDefault();
        if (errorBox) {
          errorBox.textContent = "Please select at least one interest or skill so we can calculate matches.";
          errorBox.style.display = "block";
        }
      }
    });

    syncModeCards();
    updateCounters();
  }

  /* 3. Persistent roadmap checklist progress (results, detail, and roadmaps pages) */
  const progressCheckboxes = document.querySelectorAll("input[data-progress-key]");
  if (progressCheckboxes.length > 0) {
    const saved = readProgress();

    function refreshTrackProgress() {
      const trackItems = document.querySelectorAll("input[data-track-item='true']");
      const label = document.getElementById("track-progress-label");
      const bar = document.getElementById("track-progress-bar");
      if (!trackItems.length || !label || !bar) return;

      let doneCount = 0;
      trackItems.forEach((cb) => {
        if (cb.checked) doneCount += 1;
      });
      const pct = Math.round((doneCount / trackItems.length) * 100);
      label.textContent = `${pct}%`;
      bar.style.width = `${pct}%`;
    }

    progressCheckboxes.forEach((cb) => {
      const key = cb.dataset.progressKey;
      const row = cb.closest(".roadmap-item");
      cb.checked = Boolean(saved[key]);
      if (row) row.classList.toggle("done", cb.checked);

      cb.addEventListener("change", () => {
        const current = readProgress();
        if (cb.checked) {
          current[key] = true;
        } else {
          delete current[key];
        }
        writeProgress(current);
        if (row) row.classList.toggle("done", cb.checked);
        refreshTrackProgress();
      });
    });

    const resetTrackBtn = document.getElementById("reset-track-btn");
    if (resetTrackBtn) {
      resetTrackBtn.addEventListener("click", () => {
        const prefix = resetTrackBtn.dataset.trackPrefix || "";
        const current = readProgress();
        Object.keys(current).forEach((k) => {
          if (prefix && k.startsWith(prefix)) delete current[k];
        });
        writeProgress(current);
        document.querySelectorAll("input[data-track-item='true']").forEach((cb) => {
          cb.checked = false;
          const row = cb.closest(".roadmap-item");
          if (row) row.classList.remove("done");
        });
        refreshTrackProgress();
      });
    }

    refreshTrackProgress();
  }

  /* 4. Results page: print & download JSON report */
  const printBtn = document.getElementById("print-report-btn");
  if (printBtn) {
    printBtn.addEventListener("click", () => window.print());
  }

  const downloadBtn = document.getElementById("download-report-btn");
  const reportDataNode = document.getElementById("report-data-json");
  if (downloadBtn && reportDataNode) {
    downloadBtn.addEventListener("click", () => {
      try {
        const text = reportDataNode.textContent || "{}";
        const parsed = JSON.parse(text);
        const blob = new Blob([JSON.stringify(parsed, null, 2)], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "career-guidance-report.json";
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);
      } catch (_err) {
        // Ignore download failure
      }
    });
  }
})();
