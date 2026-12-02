/* ==========================================================================
   FitPlanner - main.js
   Author: Aryan Harpal
   Plain JS, no jQuery - didn't want another dependency just for this.
   Small, dependency-free helpers:
     1. Dark / light theme toggle (saved in localStorage)
     2. Scroll-reveal animation
     3. Animated number counters
     4. Workout form helpers (equipment toggle, live BMI preview)
     5. Weight progress chart (Chart.js)
     6. Confirm-before-delete
   ========================================================================== */
(function () {
  "use strict";

  /* ---------- 1. Theme toggle ---------- */
  var root = document.documentElement;
  var toggle = document.getElementById("themeToggle");

  function applyTheme(theme) {
    root.setAttribute("data-bs-theme", theme);
    if (toggle) {
      toggle.innerHTML = theme === "dark"
        ? '<i class="bi bi-sun-fill"></i>' : '<i class="bi bi-moon-stars-fill"></i>';
      toggle.setAttribute("aria-label", theme === "dark" ? "Switch to light mode" : "Switch to dark mode");
    }
  }
  applyTheme(root.getAttribute("data-bs-theme") || "light");

  if (toggle) {
    toggle.addEventListener("click", function () {
      var next = root.getAttribute("data-bs-theme") === "dark" ? "light" : "dark";
      try { localStorage.setItem("fp-theme", next); } catch (e) { /* storage blocked */ }
      applyTheme(next);
      if (window.fpChart) { drawChart(); }       // re-colour the chart for the new theme
    });
  }

  /* ---------- 2. Scroll reveal ---------- */
  var revealEls = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("visible");
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add("visible"); });
  }

  /* ---------- 3. Animated counters: <span data-count="1200"> ---------- */
  document.querySelectorAll("[data-count]").forEach(function (el) {
    var target = parseFloat(el.dataset.count);
    var suffix = el.dataset.suffix || "";
    var start = null;
    function step(ts) {
      if (!start) { start = ts; }
      var p = Math.min((ts - start) / 1200, 1);
      el.textContent = Math.round(target * p).toLocaleString() + suffix;
      if (p < 1) { requestAnimationFrame(step); }
    }
    requestAnimationFrame(step);
  });

  /* ---------- Animate progress bars from 0 to their width ---------- */
  document.querySelectorAll(".progress-bar[data-width]").forEach(function (bar) {
    bar.style.width = "0%";
    setTimeout(function () { bar.style.width = bar.dataset.width + "%"; }, 150);
  });
  var marker = document.querySelector(".bmi-marker[data-pos]");
  if (marker) {
    marker.style.left = "0%";
    setTimeout(function () { marker.style.left = marker.dataset.pos + "%"; }, 200);
  }

  /* ---------- 4. Workout form helpers ---------- */
  var location = document.getElementById("location");
  var equipBox = document.getElementById("equipmentBox");
  if (location && equipBox) {
    var syncEquip = function () {
      equipBox.style.display = location.value === "gym" ? "none" : "";
      var note = document.getElementById("gymNote");
      if (note) { note.style.display = location.value === "gym" ? "" : "none"; }
    };
    location.addEventListener("change", syncEquip);
    syncEquip();
  }

  var h = document.getElementById("height_cm");
  var w = document.getElementById("weight_kg");
  var out = document.getElementById("bmiPreview");
  if (h && w && out) {
    var showBmi = function () {
      var hm = parseFloat(h.value) / 100, wk = parseFloat(w.value);
      if (!hm || !wk) { out.textContent = "Enter height and weight"; return; }
      var bmi = wk / (hm * hm);
      var cat = bmi < 18.5 ? "Underweight" : bmi < 25 ? "Normal" : bmi < 30 ? "Overweight" : "Obese";
      out.textContent = bmi.toFixed(1) + " - " + cat;
    };
    h.addEventListener("input", showBmi);
    w.addEventListener("input", showBmi);
    showBmi();
  }

  /* ---------- 5. Weight chart ---------- */
  var canvas = document.getElementById("weightChart");
  function drawChart() {
    if (!canvas || typeof Chart === "undefined") { return; }
    var labels = JSON.parse(canvas.dataset.labels || "[]");
    var values = JSON.parse(canvas.dataset.values || "[]");
    var dark = root.getAttribute("data-bs-theme") === "dark";
    var text = dark ? "#cfcdf5" : "#4b4872";
    if (window.fpChart) { window.fpChart.destroy(); }
    window.fpChart = new Chart(canvas, {
      type: "line",
      data: { labels: labels, datasets: [{
        label: "Weight (kg)", data: values, borderColor: "#6c5ce7",
        backgroundColor: "rgba(108,92,231,.18)", fill: true, tension: .35,
        pointBackgroundColor: "#00cec9", pointRadius: 5 }] },
      options: { responsive: true, maintainAspectRatio: false,
        plugins: { legend: { labels: { color: text } } },
        scales: { x: { ticks: { color: text }, grid: { display: false } },
                  y: { ticks: { color: text }, grid: { color: "rgba(130,120,200,.18)" } } } }
    });
  }
  if (canvas) { drawChart(); }

  /* ---------- 6. Confirm before deleting ---------- */
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      if (!window.confirm(form.dataset.confirm)) { e.preventDefault(); }
    });
  });
})();
