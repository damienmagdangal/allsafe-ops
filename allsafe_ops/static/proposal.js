// Private planning calculator. Only an explicit append copies the text to a workbook.
export function quote(brief, currency, rate, hours, buffer, support) {
  if (!["PHP", "USD"].includes(currency) ||
      ![rate,hours,buffer,support].every(Number.isSafeInteger) ||
      rate < 1 || rate > 100000 || hours < 1 || hours > 40 ||
      buffer < 0 || buffer > 50 || support < 0 || support > 90) return null;
  const money = new Intl.NumberFormat("en-PH", {
    style: "currency", currency, currencyDisplay: "code", minimumFractionDigits: 2,
  });
  const [low, high] = brief.hours;
  const ceiling = Math.ceil(high * (100 + buffer) / 100);
  return [
    "Training proposal for " + brief.client + " · " + brief.title,
    brief.goal,
    brief.constraint,
    "Estimate " + low + "–" + high + " hours at " + money.format(rate) + " per hour.",
    "Base range " + money.format(low * rate) + "–" + money.format(high * rate) + ".",
    "Allow " + buffer + "% contingency on the upper estimate. Cap work at " + ceiling +
      " hours (" + money.format(ceiling * rate) + ") without further approval.",
    "Reserve up to " + Math.ceil(ceiling / hours) + " weeks at " + hours + " hours per week.",
    "Agree on access, backup, change window, rollback trigger and sign-off owner before work.",
    "Acceptance requires all three tests in the brief. " + brief.handover,
    support ? "Include defect review for " + support + " days after sign-off." : "Support ends at handover.",
    "Exclude third-party costs and ongoing maintenance. Quote additional requests separately.",
  ].join("\n");
}

export function planner() {
  return `<details class="stack" id="proposal">
    <summary>Rehearse a freelance proposal</summary>
    <p>Ask about the outage cost, acceptable downtime, access owner and last verified backup.
    Use a fictional rate. The calculation excludes taxes, fees and exchange rates.</p>
    <div class="project-pair">
      <label>Quote currency<select name="currency"><option>PHP</option><option>USD</option></select></label>
      <label>Hourly rate<input type="number" min="1" max="100000" name="rate" placeholder="Whole units"></label>
      <label>Hours available per week<input type="number" min="1" max="40" name="weekly" value="8"></label>
      <label>Contingency percent<input type="number" min="0" max="50" name="buffer" value="0"></label>
      <label>Defect review days<input type="number" min="0" max="90" name="support" value="0"></label>
    </div>
    <p>Contingency rounds up to whole hours. Calendar time rounds up to whole weeks.</p>
    <output aria-live="polite"></output>
    <button type="button" disabled>Append to private scope</button>
    <p role="status"></p>
    <p>Only the appended text is saved with your workbook. It stays out of the Markdown export.</p>
    <details><summary>Practice a change request</summary>
      <p>The client adds a second server before the deadline. Draft a response in the scope field.
      Identify the new risk, revised fee, decision owner and earliest safe window.</p>
      <p>Check your response against the original exclusions. Keep the original deliverable on schedule unless the client approves a revision.</p>
    </details>
  </details>`;
}

export function bindPlanner(root, scope, brief) {
  const button = root.querySelector("button"), text = root.querySelector("output");
  const status = root.querySelector("[role=status]");
  const input = name => root.querySelector("[name="+name+"]");
  function update() {
    const draft = quote(brief,input("currency").value,...["rate","weekly","buffer","support"].map(k=>input(k).valueAsNumber));
    text.textContent = draft || "Enter a whole hourly rate and check the field limits.";
    button.disabled = !draft;
    status.textContent = "";
  }
  root.addEventListener("input",update);
  button.onclick = () => {
    if (scope.value.includes(text.textContent)) {
      status.textContent = "This proposal is already in scope.";
      return;
    }
    const value = [scope.value,text.textContent].filter(Boolean).join("\n\n");
    if (value.length > scope.maxLength) {
      status.textContent = "The proposal will not fit. Shorten the private scope or copy selected lines.";
      return;
    }
    scope.value = value;
    scope.dispatchEvent(new Event("input",{bubbles:true}));
    status.textContent = "Appended. Review your scope and select Save draft.";
  };
  update();
}
