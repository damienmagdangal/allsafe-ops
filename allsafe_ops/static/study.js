import { icon } from "./icons.js";

// Keep every exercise mounted. Focus mode only hides the other sections.
export function study(
  { app, esc: e, model, me, link, notice },
  track,
  id,
  direct,
) {
  const article = app.querySelector("article.unit");
  if (!article) return;
  const sections = [...article.children].filter((x) =>
    x.matches(".panel,.projects"),
  );
  const exam = sections.findIndex((s) => s.querySelector(".quiz"));
  if (exam < 0) return;
  const unit = model[track].find((t) => t.id === +id);
  const shift = model.campaign.enabled && model.campaign.active;
  const assigned = shift && shift.track === track && shift.unit === unit.id;
  const signal = new AbortController();
  const nav = app.querySelector(".course-nav");
  if (nav) {
    const toggle = document.createElement("button");
    toggle.className = "course-toggle";
    nav.id = "lesson-tools";
    toggle.setAttribute("aria-controls", nav.id);
    toggle.setAttribute("aria-expanded", "false");
    toggle.innerHTML =
      icon("layers", 16) + " Pathway menu " + icon("chevron", 14);
    toggle.onclick = () =>
      toggle.setAttribute(
        "aria-expanded",
        toggle.getAttribute("aria-expanded") !== "true",
      );
    nav.before(toggle);
  }
  const bar = document.createElement("nav");
  bar.className = "study-strip";
  bar.setAttribute("aria-label", "Lesson sections");
  const key = "allsafe:" + me.id + ":bookmark:" + track + "/" + id;
  let bookmark = null;
  try {
    const stored = localStorage.getItem(key);
    if (stored !== null && sections[+stored]) bookmark = +stored;
  } catch {}
  const titles = sections.map((s) =>
    s.querySelector("h2,h3").textContent.replace(/^[A-Z] (?:· )|^[A-Z]\. /, ""),
  );
  bar.innerHTML = `<div class="step-dots">${titles.map((t, i) => `<button title="${e(t)}" aria-label="Section ${i + 1} · ${e(t)}" data-part="${i}"><span></span></button>`).join("")}</div>
  <div class="study-actions">
    <button aria-label="Previous section" class="prev-part">${icon("chevron", 16)}</button>
    <select aria-label="Jump to lesson section">${titles.map((name, i) => `<option value="${i}">${i + 1}/${sections.length} · ${e(name)}</option>`).join("")}</select>
    <button aria-label="Next section" class="next-part">${icon("chevron", 16)}</button>
    <button class="focus-mode" aria-pressed="false">Focus</button>
    <button title="Bookmark section in this browser" aria-label="Bookmark section" class="save-part">${icon("book", 16)}</button>
    <button class="resume-part"></button>
    <button class="quiz-jump">Assessment</button>
    ${assigned ? link("shift", "Return to shift", "btn") : ""}
  </div>`;
  sections[0].before(bar);
  const $ = (s) => bar.querySelector(s);
  let position = direct ? exam : 0,
    focus = false,
    frame;
  const footer = document.createElement("div");
  footer.className = "focus-next actions";
  footer.hidden = true;
  article.append(footer);
  const next = document.createElement("button");
  next.className = "primary";
  footer.append(next);
  const select = $("select");
  function mark(i) {
    position = i;
    select.value = i;
    $(".prev-part").disabled = i === 0;
    $(".next-part").disabled = i === sections.length - 1;
    $(".save-part").setAttribute("aria-pressed", bookmark === i);
    $(".resume-part").hidden = bookmark === null;
    $(".resume-part").textContent = "Saved · " + (bookmark + 1);
    $(".resume-part").title = titles[bookmark] || "";
    bar.querySelectorAll("[data-part]").forEach((b, n) => {
      b.classList.toggle("behind", n < i);
      if (n === i) b.setAttribute("aria-current", "step");
      else b.removeAttribute("aria-current");
    });
    footer.hidden = !focus || i === sections.length - 1;
    if (!footer.hidden)
      next.textContent = "Continue to " + titles[i + 1] + " →";
  }
  function go(i) {
    mark(i);
    sections.forEach((s, j) => (s.hidden = focus && i !== j));
    const section = sections[i];
    section.tabIndex = -1;
    section.focus({ preventScroll: true });
    section.scrollIntoView({ block: "start" });
  }
  $(".focus-mode").onclick = (ev) => {
    focus = !focus;
    ev.currentTarget.textContent = focus ? "Show all" : "Focus";
    ev.currentTarget.setAttribute("aria-pressed", focus);
    go(position);
  };
  $(".save-part").onclick = () => {
    try {
      if (bookmark === position) {
        localStorage.removeItem(key);
        bookmark = null;
      } else {
        localStorage.setItem(key, String(position));
        bookmark = position;
      }
      mark(position);
      notice(
        bookmark === null
          ? "Bookmark removed."
          : "Section saved on this browser.",
      );
    } catch {
      notice("Browser storage is unavailable.");
    }
  };
  $(".resume-part").onclick = () => go(bookmark);
  select.onchange = () => go(+select.value);
  $(".prev-part").onclick = () => go(position - 1);
  $(".next-part").onclick = next.onclick = () => go(position + 1);
  $(".quiz-jump").onclick = () => go(exam);
  bar
    .querySelectorAll("[data-part]")
    .forEach((b) => (b.onclick = () => go(+b.dataset.part)));
  const start = article.querySelector("#assessment-start") || sections[exam];
  if (!start.id) {
    start.id = "assessment-start";
    start.tabIndex = -1;
  }
  article
    .querySelector("#ready")
    ?.addEventListener("click", () => go(exam), { signal: signal.signal });
  if (direct)
    app.querySelector('a[href$="/assessment"]')?.addEventListener(
      "click",
      () => {
        if (focus) go(exam);
      },
      { capture: true, signal: signal.signal },
    );
  const end = document.createElement("div");
  end.className = "lesson-end";
  sections[exam].querySelector(".quiz-score").after(end);
  function score(state) {
    $(".quiz-jump").textContent = state.passed
      ? "Passed · " + state.score + "%"
      : "Quiz · " + state.attempted + "/" + state.total;
    $(".quiz-jump").title = "Go to assessment";
    end.hidden = !state.passed;
    if (state.passed) {
      end.innerHTML = `<div>${icon("check", 19)} <strong>Assessment passed</strong></div>
        <p>${state.first} correct on the first try · ${state.retries} retries. ${state.missed.length ? "Revisit the questions you missed before moving on." : "All correct on your first attempt."}</p>
        <div class="actions">${assigned ? link("shift", shift.resolved ? "Prepare handover" : "Resume case", "btn primary") : ""}<button>Review takeaways →</button>${link("skills", "Skill map")}</div>`;
      end.querySelector("button").onclick = () => go(sections.length - 1);
    }
  }
  score(unit);
  article.addEventListener("assessment-change", (ev) => score(ev.detail), {
    signal: signal.signal,
  });
  mark(position);
  const trackScroll = () => {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(() => {
      if (focus || !bar.isConnected) return;
      const line = Math.max(0, bar.getBoundingClientRect().bottom) + 55;
      const bottom =
        Math.ceil(scrollY + innerHeight) >=
        document.documentElement.scrollHeight;
      const n = bottom
        ? sections.length - 1
        : sections.findLastIndex((s) => s.getBoundingClientRect().top <= line);
      if (Math.max(0, n) !== position) mark(Math.max(0, n));
    });
  };
  window.addEventListener("scroll", trackScroll, {
    passive: true,
    signal: signal.signal,
  });
  const resize = new ResizeObserver(() =>
    article.style.setProperty("--study-height", bar.offsetHeight + "px"),
  );
  resize.observe(bar);
  return () => {
    signal.abort();
    cancelAnimationFrame(frame);
    resize.disconnect();
  };
}
