"""Static site exporter for GitHub Pages hosting.

Renders every Flask page from the existing Jinja2 templates, exports the
career catalog and fitted scikit-learn DecisionTreeClassifier into static
JavaScript data, and rewrites links to clean relative paths so the entire
interactive website works natively on GitHub Pages without a Python server.

Usage:
    python3 build_static.py          # builds into ./_site
    python3 build_static.py --out D  # builds into custom directory D
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

from app import MODE_LABELS, app
from career_model import MODEL_METADATA, model, vectorizer
from recommender import (
    ALL_INTERESTS,
    ALL_SKILLS,
    CAREERS,
    CATEGORIES,
    EDUCATION_LEVELS,
    SAMPLE_PROFILES,
    WORK_STYLES,
)

STATIC_ENGINE_JS = r"""/* Client-side engine for the static GitHub Pages build.
 * Replicates recommender.py + career_model.py (exported DecisionTreeClassifier)
 * so every page works interactively with no Python backend required.
 */
(function () {
  "use strict";

  const DATA = window.CAREER_STATIC_DATA;
  if (!DATA) return;

  const PROGRESS_KEY = "career_guidance_progress_v1";
  const SESSION_INPUT_KEY = "career_guidance_last_input_v1";

  function escapeHtml(str) {
    return String(str == null ? "" : str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function readProgress() {
    try {
      return JSON.parse(localStorage.getItem(PROGRESS_KEY) || "{}");
    } catch (_e) {
      return {};
    }
  }

  function writeProgress(data) {
    try {
      localStorage.setItem(PROGRESS_KEY, JSON.stringify(data));
    } catch (_e) {}
  }

  function rootPrefix() {
    return document.body.dataset.root || "./";
  }

  function predictTreeProbs(interests, skills) {
    const featMap = {};
    interests.forEach((i) => { featMap["interest_" + i] = 1; });
    skills.forEach((s) => { featMap["skill_" + s] = 1; });

    const tree = DATA.tree;
    let node = 0;
    while (tree.children_left[node] !== -1) {
      const featName = tree.feature_names[tree.feature[node]];
      const val = featMap[featName] ? 1 : 0;
      if (val <= tree.threshold[node]) {
        node = tree.children_left[node];
      } else {
        node = tree.children_right[node];
      }
    }

    const counts = tree.value[node];
    const total = counts.reduce((a, b) => a + b, 0) || 1;
    const probMap = {};
    let topClass = tree.classes[0];
    let topVal = -1;
    tree.classes.forEach((cls, idx) => {
      const raw = counts[idx] / total;
      probMap[cls] = Math.round(raw * 1000) / 10;
      if (counts[idx] > topVal) {
        topVal = counts[idx];
        topClass = cls;
      }
    });
    return { topClass, probMap };
  }

  function computeRecommendations(interests, skills, workStyle, mode) {
    const normMode = ["hybrid", "baseline", "ml"].includes(mode) ? mode : "hybrid";
    const selI = new Set(interests);
    const selS = new Set(skills);
    const hasInput = interests.length > 0 || skills.length > 0;
    const { topClass, probMap } = predictTreeProbs(interests, skills);

    const enriched = DATA.careers.map((career) => {
      const matchedI = career.interests.filter((x) => selI.has(x)).sort();
      const matchedS = career.skills.filter((x) => selS.has(x)).sort();
      const missingS = career.skills.filter((x) => !selS.has(x)).sort();
      const totalPossible = career.interests.length + career.skills.length;
      const matchedCount = matchedI.length + matchedS.length;

      const baseScore = totalPossible ? Math.round((100 * matchedCount) / totalPossible) : 0;
      const interestScore = career.interests.length
        ? Math.round((100 * matchedI.length) / career.interests.length)
        : 0;
      const skillScore = career.skills.length
        ? Math.round((100 * matchedS.length) / career.skills.length)
        : 0;
      const workStyleMatch = Boolean(workStyle && career.work_styles.includes(workStyle));
      const styleBonus = workStyleMatch ? 6 : 0;
      const baselineScore = matchedCount > 0 ? Math.min(100, baseScore + styleBonus) : 0;

      const mlProb = hasInput ? (probMap[career.title] || 0) : 0;
      const isMlTop = hasInput && career.title === topClass;
      let finalScore = 0;
      if (normMode === "baseline") {
        finalScore = baselineScore;
      } else if (normMode === "ml") {
        finalScore = hasInput ? Math.round(0.55 * baselineScore + 0.45 * mlProb) : 0;
      } else {
        finalScore = hasInput ? Math.min(100, Math.round(0.75 * baselineScore + 0.25 * mlProb)) : 0;
      }

      return {
        ...career,
        score: finalScore,
        baseline_score: baselineScore,
        interest_score: interestScore,
        skill_score: skillScore,
        work_style_match: workStyleMatch,
        matched_interests: matchedI,
        matched_skills: matchedS,
        missing_skills: missingS,
        ml_probability: mlProb,
        ml_prediction: isMlTop,
      };
    });

    if (normMode === "ml") {
      enriched.sort((a, b) =>
        (Number(b.ml_prediction) - Number(a.ml_prediction)) ||
        (b.ml_probability - a.ml_probability) ||
        (b.baseline_score - a.baseline_score)
      );
    } else {
      enriched.sort((a, b) =>
        (b.score - a.score) ||
        (Number(b.ml_prediction) - Number(a.ml_prediction)) ||
        (b.skill_score - a.skill_score) ||
        (b.matched_interests.length - a.matched_interests.length)
      );
    }

    return {
      mode: normMode,
      mode_label: DATA.mode_labels[normMode],
      ml_top_career: hasInput ? topClass : null,
      ml_top_probability: hasInput ? (probMap[topClass] || 0) : 0,
      top_results: enriched.slice(0, 3),
      other_results: enriched.slice(3),
    };
  }

  /* 1. Assessment page: preselect query params & redirect client-side */
  const assessmentForm = document.getElementById("assessment-form");
  if (assessmentForm) {
    const params = new URLSearchParams(window.location.search);
    const preI = params.get("interest");
    const preS = params.get("skill");
    if (preI) {
      assessmentForm.querySelectorAll("input[name='interests']").forEach((cb) => {
        if (cb.value === preI) {
          cb.checked = true;
          cb.dispatchEvent(new Event("change"));
        }
      });
    }
    if (preS) {
      assessmentForm.querySelectorAll("input[name='skills']").forEach((cb) => {
        if (cb.value === preS) {
          cb.checked = true;
          cb.dispatchEvent(new Event("change"));
        }
      });
    }

    assessmentForm.addEventListener("submit", (event) => {
      if (event.defaultPrevented) return;
      event.preventDefault();
      const edu = document.getElementById("education");
      const interests = Array.from(assessmentForm.querySelectorAll("input[name='interests']:checked")).map((c) => c.value);
      const skills = Array.from(assessmentForm.querySelectorAll("input[name='skills']:checked")).map((c) => c.value);
      if ((edu && !edu.value) || (!interests.length && !skills.length)) return;

      const payload = {
        name: (document.getElementById("name").value || "").trim() || "Student",
        education: edu ? edu.value : "Undergraduate",
        work_style: (document.getElementById("work_style").value || "").trim(),
        mode: (assessmentForm.querySelector("input[name='mode']:checked") || {}).value || "hybrid",
        interests,
        skills,
      };
      try {
        sessionStorage.setItem(SESSION_INPUT_KEY, JSON.stringify(payload));
      } catch (_e) {}

      const q = new URLSearchParams();
      q.set("name", payload.name);
      q.set("education", payload.education);
      if (payload.work_style) q.set("work_style", payload.work_style);
      q.set("mode", payload.mode);
      payload.interests.forEach((x) => q.append("interest", x));
      payload.skills.forEach((x) => q.append("skill", x));
      window.location.href = rootPrefix() + "results/?" + q.toString();
    });
  }

  /* 2. Careers directory: instant client-side filtering & search */
  const careerGrid = document.getElementById("static-careers-grid");
  if (careerGrid) {
    const searchForm = document.querySelector(".search-form");
    const searchInput = document.getElementById("career-search");
    const tabs = Array.from(document.querySelectorAll(".filter-tab"));
    let activeCat = new URLSearchParams(window.location.search).get("category") || "All";
    let query = new URLSearchParams(window.location.search).get("q") || "";
    if (searchInput) searchInput.value = query;

    function renderCareers() {
      tabs.forEach((t) => t.classList.toggle("active", t.dataset.category === activeCat));
      const normQ = query.trim().toLowerCase();
      const filtered = DATA.careers.filter((c) => {
        if (activeCat !== "All" && c.category !== activeCat) return false;
        if (!normQ) return true;
        const hay = [c.title, c.category, c.tagline, c.summary, ...c.interests, ...c.skills].join(" ").toLowerCase();
        return hay.includes(normQ);
      });

      if (!filtered.length) {
        careerGrid.className = "";
        careerGrid.innerHTML = `
          <div class="card card-flat" style="text-align: center; padding: 48px 24px;">
            <h3>No matching career paths found</h3>
            <p class="muted" style="margin-top: 8px;">Try clearing your search term or switching back to all categories.</p>
            <button type="button" class="btn btn-secondary btn-sm" id="static-reset-filters" style="margin-top: 12px;">Reset filters</button>
          </div>`;
        const resetBtn = document.getElementById("static-reset-filters");
        if (resetBtn) resetBtn.addEventListener("click", () => {
          activeCat = "All"; query = "";
          if (searchInput) searchInput.value = "";
          renderCareers();
        });
        return;
      }

      careerGrid.className = "grid-3";
      careerGrid.innerHTML = filtered.map((c) => `
        <article class="card card-interactive career-card">
          <span class="badge badge-neutral" style="align-self: flex-start;">${escapeHtml(c.category)}</span>
          <h2 class="career-card-title" style="font-family: var(--font-body); font-weight: 700;">
            <a href="${rootPrefix()}careers/${escapeHtml(c.slug)}/">${escapeHtml(c.title)}</a>
          </h2>
          <p class="career-card-tagline">${escapeHtml(c.tagline)}</p>
          <div class="chip-row" style="margin-bottom: 14px;">
            ${c.skills.map((s) => `<span class="chip">${escapeHtml(s)}</span>`).join("")}
          </div>
          <div class="career-card-footer">
            <a href="${rootPrefix()}careers/${escapeHtml(c.slug)}/" style="font-size: 0.88rem; font-weight: 600;">View full guide →</a>
            <a href="${rootPrefix()}roadmaps/${escapeHtml(c.slug)}/" class="muted" style="font-size: 0.84rem;">Roadmap</a>
          </div>
        </article>`).join("");
    }

    tabs.forEach((t) => {
      t.addEventListener("click", (e) => {
        e.preventDefault();
        activeCat = t.dataset.category || "All";
        renderCareers();
      });
    });

    if (searchForm && searchInput) {
      searchForm.addEventListener("submit", (e) => {
        e.preventDefault();
        query = searchInput.value || "";
        renderCareers();
      });
      searchInput.addEventListener("input", () => {
        query = searchInput.value || "";
        renderCareers();
      });
    }

    renderCareers();
  }

  /* 3. Results page: render full personalized report client-side */
  const resultsRoot = document.getElementById("static-results-root");
  if (resultsRoot) {
    const params = new URLSearchParams(window.location.search);
    let input = null;

    if (params.getAll("interest").length || params.getAll("skill").length) {
      input = {
        name: params.get("name") || "Student",
        education: params.get("education") || "Undergraduate",
        work_style: params.get("work_style") || "",
        mode: params.get("mode") || "hybrid",
        interests: params.getAll("interest").filter((x) => DATA.interests.includes(x)),
        skills: params.getAll("skill").filter((x) => DATA.skills.includes(x)),
      };
    } else {
      try {
        const stored = sessionStorage.getItem(SESSION_INPUT_KEY);
        if (stored) input = JSON.parse(stored);
      } catch (_e) {}
    }

    if (!input || (!input.interests.length && !input.skills.length)) {
      const sample = DATA.sample_profiles[0];
      input = {
        name: sample.name,
        education: sample.education,
        work_style: sample.work_style,
        mode: "hybrid",
        interests: sample.interests.slice(),
        skills: sample.skills.slice(),
        is_demo: true,
      };
    }

    const outcome = computeRecommendations(input.interests, input.skills, input.work_style, input.mode);
    const wsObj = DATA.work_styles.find((w) => w.id === input.work_style);
    const subtitle = document.getElementById("static-results-meta");
    const heading = document.getElementById("static-results-title");
    if (heading) heading.textContent = "Career matches for " + input.name;
    if (subtitle) {
      subtitle.innerHTML =
        `Education: <strong>${escapeHtml(input.education)}</strong>` +
        (wsObj ? ` · Work style: <strong>${escapeHtml(wsObj.label)}</strong>` : "") +
        (input.is_demo ? ` · <span class="badge badge-amber">Sample preview</span>` : "");
    }

    const savedProgress = readProgress();
    const prefix = rootPrefix();

    const cardsHtml = outcome.top_results.map((career, idx) => {
      const matchedHtml = career.matched_skills.length
        ? career.matched_skills.map((s) => `<span class="chip chip-matched">✓ ${escapeHtml(s)}</span>`).join("")
        : `<span class="muted" style="font-size: 0.9rem;">No direct skill matches yet — great starting slate.</span>`;
      const missingHtml = career.missing_skills.length
        ? career.missing_skills.map((s) => `<span class="chip chip-missing">+ ${escapeHtml(s)}</span>`).join("")
        : `<span class="chip chip-matched">All starter profile skills covered</span>`;
      const stepsHtml = career.roadmap.map((step, sIdx) => {
        const key = `${career.slug}-step-${sIdx}`;
        const checked = Boolean(savedProgress[key]);
        return `<li class="roadmap-item ${checked ? "done" : ""}">
          <input type="checkbox" data-progress-key="${escapeHtml(key)}" id="chk-${escapeHtml(key)}" ${checked ? "checked" : ""}>
          <span>${escapeHtml(step)}</span>
        </li>`;
      }).join("");

      return `
        <article class="result-card ${idx === 0 ? "rank-1" : ""}">
          <div class="result-top">
            <div>
              <div style="display: flex; flex-wrap: wrap; align-items: center; gap: 8px;">
                <span class="result-rank">Match #${idx + 1}</span>
                <span class="badge badge-neutral">${escapeHtml(career.category)}</span>
                ${career.ml_prediction ? `<span class="badge badge-accent">Decision Tree top pick</span>` : ""}
                ${career.work_style_match ? `<span class="badge badge-amber">Work style aligned</span>` : ""}
              </div>
              <h3 class="result-title">${escapeHtml(career.title)}</h3>
              <p class="muted">${escapeHtml(career.tagline)}</p>
            </div>
            <div class="score-pill">
              <span class="score-number">${career.score}%</span>
              <span class="score-caption">${escapeHtml(outcome.mode.charAt(0).toUpperCase() + outcome.mode.slice(1))} score</span>
            </div>
          </div>
          <div class="progress-track" aria-label="Match score bar">
            <div class="progress-fill" style="width: ${career.score}%;"></div>
          </div>
          <div class="breakdown-row">
            <div class="breakdown-item"><span>Interest overlap</span><strong>${career.interest_score}%</strong></div>
            <div class="breakdown-item"><span>Skill overlap</span><strong>${career.skill_score}%</strong></div>
            <div class="breakdown-item"><span>ML class probability</span><strong>${career.ml_probability.toFixed(1)}%</strong></div>
          </div>
          <div class="result-columns">
            <div><h4 class="result-subhead">Skills you already selected</h4><div class="chip-row">${matchedHtml}</div></div>
            <div><h4 class="result-subhead">Skills to explore next</h4><div class="chip-row">${missingHtml}</div></div>
          </div>
          <div style="margin-bottom: 20px;">
            <h4 class="result-subhead">Suggested learning roadmap (click to track progress)</h4>
            <ul class="roadmap-list">${stepsHtml}</ul>
          </div>
          <div class="no-print" style="display: flex; flex-wrap: wrap; gap: 10px; padding-top: 14px; border-top: 1px solid var(--border);">
            <a href="${prefix}careers/${escapeHtml(career.slug)}/" class="btn btn-primary btn-sm">Open full career guide</a>
            <a href="${prefix}roadmaps/${escapeHtml(career.slug)}/" class="btn btn-secondary btn-sm">Detailed phased roadmap</a>
          </div>
        </article>`;
    }).join("");

    const otherRowsHtml = outcome.other_results.map((item) => `
      <tr>
        <td><a href="${prefix}careers/${escapeHtml(item.slug)}/" style="font-weight: 600;">${escapeHtml(item.title)}</a></td>
        <td>${escapeHtml(item.category)}</td>
        <td class="mono"><strong>${item.score}%</strong></td>
        <td class="mono">${item.interest_score}%</td>
        <td class="mono">${item.skill_score}%</td>
        <td class="mono">${item.ml_probability.toFixed(1)}%</td>
        <td class="muted">${escapeHtml(item.missing_skills.length ? item.missing_skills.join(", ") : "None")}</td>
      </tr>`).join("");

    resultsRoot.innerHTML = `
      <div class="summary-strip">
        <div class="summary-tile"><div class="summary-tile-label">Top match</div><div class="summary-tile-value">${escapeHtml(outcome.top_results[0].title)}</div></div>
        <div class="summary-tile"><div class="summary-tile-label">Engine used</div><div class="summary-tile-value">${escapeHtml(outcome.mode.charAt(0).toUpperCase() + outcome.mode.slice(1))}</div></div>
        <div class="summary-tile"><div class="summary-tile-label">ML model pick</div><div class="summary-tile-value">${escapeHtml(outcome.ml_top_career || "—")}</div></div>
        <div class="summary-tile"><div class="summary-tile-label">Inputs analyzed</div><div class="summary-tile-value">${input.interests.length} interests · ${input.skills.length} skills</div></div>
      </div>

      <div class="card card-flat" style="margin-bottom: 28px; padding: 18px 22px;">
        <div style="display: flex; flex-wrap: wrap; gap: 20px; align-items: center;">
          <div>
            <span class="subtle" style="font-size: 0.78rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em;">Your interests:</span>
            <div class="chip-row" style="margin-top: 6px;">
              ${input.interests.length ? input.interests.map((x) => `<span class="chip">${escapeHtml(x)}</span>`).join("") : `<span class="subtle" style="font-size: 0.88rem;">None selected</span>`}
            </div>
          </div>
          <div>
            <span class="subtle" style="font-size: 0.78rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em;">Your skills:</span>
            <div class="chip-row" style="margin-top: 6px;">
              ${input.skills.length ? input.skills.map((x) => `<span class="chip">${escapeHtml(x)}</span>`).join("") : `<span class="subtle" style="font-size: 0.88rem;">None selected</span>`}
            </div>
          </div>
        </div>
      </div>

      <h2 style="margin-bottom: 18px;">Top 3 recommendations</h2>
      ${cardsHtml}

      <div style="margin-top: 40px;">
        <h2 style="margin-bottom: 8px;">Compare all other career paths</h2>
        <p class="muted" style="margin-bottom: 18px;">Showing every remaining career ranked by the ${escapeHtml(outcome.mode_label)} engine so the full scoring stays transparent.</p>
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>Career path</th><th>Category</th><th>Score</th><th>Interest</th><th>Skills</th><th>ML Prob.</th><th>Missing skills</th></tr>
            </thead>
            <tbody>${otherRowsHtml}</tbody>
          </table>
        </div>
      </div>

      <div class="callout callout-amber" style="margin-top: 32px;">
        <p class="callout-title">Guidance disclaimer</p>
        <p class="muted" style="font-size: 0.9rem;">
          Scores are exploratory indicators calculated directly in your browser using the exported ${escapeHtml(outcome.mode_label)} model. They are not validated predictions of hiring or salary outcomes.
        </p>
      </div>`;

    resultsRoot.querySelectorAll("input[data-progress-key]").forEach((cb) => {
      cb.addEventListener("change", () => {
        const key = cb.dataset.progressKey;
        const curr = readProgress();
        if (cb.checked) curr[key] = true; else delete curr[key];
        writeProgress(curr);
        const row = cb.closest(".roadmap-item");
        if (row) row.classList.toggle("done", cb.checked);
      });
    });

    const downloadBtn = document.getElementById("download-report-btn");
    if (downloadBtn) {
      downloadBtn.addEventListener("click", () => {
        const report = {
          name: input.name,
          education: input.education,
          mode: outcome.mode,
          ml_top_career: outcome.ml_top_career,
          selected_interests: input.interests,
          selected_skills: input.skills,
          top_matches: outcome.top_results.map((r) => r.title),
          scores: outcome.top_results.map((r) => r.score),
        };
        const blob = new Blob([JSON.stringify(report, null, 2)], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "career-guidance-report.json";
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);
      });
    }
  }
})();
"""


def export_decision_tree() -> dict:
    """Serialize the fitted scikit-learn DecisionTreeClassifier to pure JSON."""
    t = model.tree_
    return {
        "feature_names": list(vectorizer.feature_names_),
        "classes": [str(c) for c in model.classes_],
        "children_left": [int(x) for x in t.children_left],
        "children_right": [int(x) for x in t.children_right],
        "feature": [int(x) for x in t.feature],
        "threshold": [float(x) for x in t.threshold],
        "value": [[float(v) for v in row[0]] for row in t.value],
    }


def rewrite_links(html: str, prefix: str) -> str:
    """Rewrite Flask root-relative routes and static assets to relative URLs."""
    # Static assets
    html = html.replace('"/static/', f'"{prefix}static/')
    html = html.replace("'/static/", f"'{prefix}static/")

    # Specific career detail links
    html = re.sub(
        r'href="/careers/([a-z0-9-]+)(?:\?[^"]*)?"',
        lambda m: f'href="{prefix}careers/{m.group(1)}/"',
        html,
    )

    # Roadmap links with ?career=<slug>
    html = re.sub(
        r'href="/roadmaps\?career=([a-z0-9-]+)"',
        lambda m: f'href="{prefix}roadmaps/{m.group(1)}/"',
        html,
    )

    # Assessment links preserving query string
    html = re.sub(
        r'href="/assessment(\?[^"]*)?"',
        lambda m: f'href="{prefix}assessment/{m.group(1) or ""}"',
        html,
    )

    # Careers filter links preserving query string
    html = re.sub(
        r'href="/careers(\?[^"]*)?"',
        lambda m: f'href="{prefix}careers/{m.group(1) or ""}"',
        html,
    )

    # Simple static routes
    route_map = {
        'href="/"': f'href="{prefix}"',
        'href="/roadmaps"': f'href="{prefix}roadmaps/"',
        'href="/methodology"': f'href="{prefix}methodology/"',
        'action="/recommend"': f'action="{prefix}results/"',
        'action="/careers"': f'action="{prefix}careers/"',
        'href="/api/careers"': 'href="https://github.com/shrutigolakiya4-design/ai-career-guidance-website#example-api-call"',
        'href="/api/health"': 'href="https://github.com/shrutigolakiya4-design/ai-career-guidance-website#example-api-call"',
        'href="/api/careers/data-analyst"': 'href="https://github.com/shrutigolakiya4-design/ai-career-guidance-website#example-api-call"',
    }
    for src, dst in route_map.items():
        html = html.replace(src, dst)

    return html


def inject_static_assets(html: str, prefix: str) -> str:
    """Attach root path attribute plus static data and client engine scripts."""
    html = html.replace("<body>", f'<body data-root="{prefix}">', 1)
    scripts = (
        f'  <script src="{prefix}static/js/data.js" defer></script>\n'
        f'  <script src="{prefix}static/js/static-engine.js" defer></script>\n'
        f"</body>"
    )
    return html.replace("</body>", scripts, 1)


def patch_careers_page(html: str) -> str:
    """Tag career filter tabs and grid container for client-side filtering."""
    for cat in CATEGORIES:
        slug_id = "filter-" + cat.lower().replace(" ", "-").replace("&", "and")
        html = html.replace(
            f'id="{slug_id}"',
            f'id="{slug_id}" data-category="{cat}"',
        )
    html = html.replace(
        '<div class="grid-3">\n      \n      <article class="card card-interactive career-card">',
        '<div class="grid-3" id="static-careers-grid">\n      \n      <article class="card card-interactive career-card">',
    )
    # Fallback match regardless of whitespace
    if 'id="static-careers-grid"' not in html:
        html = re.sub(
            r'<div class="grid-3">(\s*<article class="card card-interactive career-card">)',
            r'<div class="grid-3" id="static-careers-grid">\1',
            html,
            count=1,
        )
    return html


def build_results_shell(client, prefix: str) -> str:
    """Create the static results page shell populated dynamically by static-engine.js."""
    base_html = client.get("/assessment").get_data(as_text=True)
    # Keep head/header/footer from base template by replacing <main>...</main>
    main_shell = """<main>
<section class="page-header">
  <div class="container">
    <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 18px;">
      <div>
        <div class="breadcrumb">
          <a href="/">Home</a>
          <span aria-hidden="true">/</span>
          <a href="/assessment">Assessment</a>
          <span aria-hidden="true">/</span>
          <span>Results</span>
        </div>
        <h1 id="static-results-title">Career match report</h1>
        <p class="page-header-lead" id="static-results-meta">Calculating personalized recommendations…</p>
      </div>
      <div class="no-print" style="display: flex; flex-wrap: wrap; gap: 10px;">
        <button type="button" class="btn btn-secondary btn-sm" id="print-report-btn">Print report</button>
        <button type="button" class="btn btn-secondary btn-sm" id="download-report-btn">Download JSON</button>
        <a href="/assessment" class="btn btn-primary btn-sm">Retake assessment</a>
      </div>
    </div>
  </div>
</section>
<section class="section" style="padding-top: 32px;">
  <div class="container" id="static-results-root"></div>
</section>
</main>"""
    html = re.sub(r"<main>.*?</main>", main_shell, base_html, flags=re.S)
    html = re.sub(
        r"<title>.*?</title>",
        "<title>Career Matches — AI Career Guidance System</title>",
        html,
    )
    html = html.replace('nav-link active', 'nav-link')
    html = rewrite_links(html, prefix)
    return inject_static_assets(html, prefix)


def build_site(out_dir: Path) -> None:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Copy static assets
    shutil.copytree("static", out_dir / "static")
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")

    # Export data + fitted DecisionTreeClassifier to static/js/data.js
    static_payload = {
        "careers": [{"title": title, **profile} for title, profile in CAREERS.items()],
        "interests": ALL_INTERESTS,
        "skills": ALL_SKILLS,
        "education_levels": EDUCATION_LEVELS,
        "work_styles": WORK_STYLES,
        "sample_profiles": SAMPLE_PROFILES,
        "mode_labels": MODE_LABELS,
        "model_meta": MODEL_METADATA,
        "tree": export_decision_tree(),
    }
    (out_dir / "static" / "js" / "data.js").write_text(
        "window.CAREER_STATIC_DATA = " + json.dumps(static_payload, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    (out_dir / "static" / "js" / "static-engine.js").write_text(
        STATIC_ENGINE_JS,
        encoding="utf-8",
    )

    client = app.test_client()

    def write_page(flask_route: str, rel_out: str, prefix: str, post_fn=None) -> None:
        resp = client.get(flask_route)
        assert resp.status_code == 200 or (flask_route == "/404-preview" and resp.status_code == 404), (
            f"Unexpected status {resp.status_code} for {flask_route}"
        )
        html = resp.get_data(as_text=True)
        if post_fn:
            html = post_fn(html)
        html = rewrite_links(html, prefix)
        html = inject_static_assets(html, prefix)
        dest = out_dir / rel_out
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html, encoding="utf-8")

    # Core pages
    write_page("/", "index.html", "./")
    write_page("/assessment", "assessment/index.html", "../")
    write_page("/careers", "careers/index.html", "../", post_fn=patch_careers_page)
    write_page("/roadmaps", "roadmaps/index.html", "../")
    write_page("/methodology", "methodology/index.html", "../")
    write_page("/404-preview", "404.html", "./")

    # Static results shell
    (out_dir / "results").mkdir(parents=True, exist_ok=True)
    (out_dir / "results" / "index.html").write_text(
        build_results_shell(client, "../"),
        encoding="utf-8",
    )

    # All 10 career detail & roadmap track pages
    for _title, profile in CAREERS.items():
        slug = profile["slug"]
        write_page(f"/careers/{slug}", f"careers/{slug}/index.html", "../../")
        write_page(f"/roadmaps?career={slug}", f"roadmaps/{slug}/index.html", "../../")

    print(f"Built static GitHub Pages site in {out_dir} ({sum(1 for _ in out_dir.rglob('*.html'))} HTML pages)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="_site", help="Output directory")
    args = parser.parse_args()
    build_site(Path(args.out))
