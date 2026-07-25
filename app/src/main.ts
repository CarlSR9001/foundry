import "./style.css";

type Verdict = "WAIT" | "PASS" | "BLOCK" | "ADOPTED";

type Stage = {
  id: string;
  eyebrow: string;
  title: string;
  detail: string;
  verdict: Verdict;
  metric: string;
};

type Scenario = {
  name: string;
  label: string;
  summary: string;
  stages: Stage[];
  receipt: Record<string, unknown>;
  sourceReceiptSha256: string;
};

const scenarios: Record<string, Scenario> = {
  blocked: {
    name: "Regression intercepted",
    label: "measured GPU negative control",
    summary:
      "The globally enabled adapter wins all 18 target discriminators and regresses all 18 retained probes. Target gains cannot average away the veto, so deployment never receives authority.",
    stages: [
      { id: "candidate", eyebrow: "candidate", title: "Bounded intervention", detail: "Artifact identity and intended scope are frozen.", verdict: "PASS", metric: "sha256 bound" },
      { id: "formal", eyebrow: "SalienceLean", title: "Formal obligation", detail: "A bounded continuity-veto theorem is machine-checked through a fixed Lean template.", verdict: "PASS", metric: "Lean checked" },
      { id: "empirical", eyebrow: "Whetstone", title: "Paired GPU cohort", detail: "Eighteen target gains arrive with eighteen retained-behavior regressions.", verdict: "BLOCK", metric: "18 ↑ · 18 ↓" },
      { id: "decision", eyebrow: "Foundry", title: "Admission decision", detail: "Independent vetoes remain separate. The regression is decisive.", verdict: "BLOCK", metric: "fail closed" },
      { id: "deploy", eyebrow: "Backplane", title: "Runtime authority", detail: "No signed package is assigned and the baseline stays put.", verdict: "WAIT", metric: "not authorized" },
      { id: "baseline", eyebrow: "ledger", title: "Next baseline", detail: "The previous deployment remains current.", verdict: "WAIT", metric: "unchanged" }
    ],
    receipt: {
      receipt_kind: "measured-scenario-summary",
      source_receipt_kind: "foundry-admission",
      source_receipt_sha256: "83faec010a0d44a55aacfe83de154d5959e8f7c18a7991392c1fc3598ba52325",
      verdict: "BLOCK",
      reason: "empirical_regression_veto",
      paired_evidence: { gains: 18, regressions: 18, ties: 2 },
      deployment_authorized: false
    },
    sourceReceiptSha256: "83faec010a0d44a55aacfe83de154d5959e8f7c18a7991392c1fc3598ba52325"
  },
  passed: {
    name: "Governed closure",
    label: "measured GPU cycle",
    summary:
      "The bounded routed system clears its required formal obligation and paired GPU cohort, deploys as a signed Backplane card, then becomes the next explicit baseline.",
    stages: [
      { id: "candidate", eyebrow: "candidate", title: "Routed adapter system", detail: "Private weights stay local; the manifest commits their artifact hash.", verdict: "PASS", metric: "artifact bound" },
      { id: "formal", eyebrow: "SalienceLean", title: "Formal obligation", detail: "A bounded continuity-veto theorem is machine-checked through a fixed Lean template.", verdict: "PASS", metric: "clean axioms" },
      { id: "empirical", eyebrow: "Whetstone", title: "Paired GPU cohort", detail: "Candidate and baseline are judged item-for-item on the same frozen cohort.", verdict: "PASS", metric: "18 ↑ · 0 ↓" },
      { id: "decision", eyebrow: "Foundry", title: "Admission decision", detail: "Every required receipt is valid, identity-bound, and independently PASS.", verdict: "PASS", metric: "p = 0.0000076" },
      { id: "deploy", eyebrow: "Backplane", title: "Signed deployment", detail: "The admitted card executes under an explicit tenant stack and budget.", verdict: "PASS", metric: "GPU receipt" },
      { id: "baseline", eyebrow: "ledger", title: "Next baseline", detail: "Adoption records the deployed candidate as the next system under exam.", verdict: "ADOPTED", metric: "cycle closed" }
    ],
    receipt: {
      receipt_kind: "measured-cycle-summary",
      source_receipt_kind: "foundry-private-artifact-gpu-cycle",
      source_receipt_sha256: "580ee395b914ba9cc47867df91415ae6756a8f04ed3d65a046b3c778f09c279c",
      verdict: "ADOPTED",
      paired_evidence: { gains: 18, regressions: 0, ties: 20 },
      router_redteam: { cases: 1280, escapes: 0 },
      backplane_git_commit: "994edeb2817cde0e3c45e93f7ea38dc7aee991cf",
      formal_authority: "SalienceLean",
      empirical_authority: "Whetstone",
      deployment_authority: "Backplane",
      claim_boundary: "bounded, verifier-gated, reversible capability change"
    },
    sourceReceiptSha256: "580ee395b914ba9cc47867df91415ae6756a8f04ed3d65a046b3c778f09c279c"
  }
};

const app = document.querySelector<HTMLDivElement>("#app");
if (!app) throw new Error("app root missing");

app.innerHTML = `
  <div class="grain" aria-hidden="true"></div>
  <header class="nav shell">
    <a class="brand" href="https://cyberelf.link" aria-label="CyberElf home">
      <span class="brand-mark">CE</span><span>CYBERELF / FOUNDRY</span>
    </a>
    <nav aria-label="Primary">
      <a href="#loop">Control loop</a>
      <a href="#stack">Stack</a>
      <a href="#boundary">Boundary</a>
      <a class="nav-cta" href="mailto:justin@cyberelf.link">Talk to us</a>
    </nav>
  </header>

  <main>
    <section class="hero shell">
      <div class="hero-copy reveal">
        <p class="kicker"><span class="pulse"></span> GOVERNED IMPROVEMENT CONTROL PLANE</p>
        <h1>Capability change,<br><em>with receipts.</em></h1>
        <p class="lede">Foundry is the transaction layer between a proposed model intervention and production. Formal obligations, paired evaluation, signed deployment, and baseline adoption must all agree—or the change stops.</p>
        <div class="hero-actions">
          <a class="button primary" href="#loop">Run the control loop <span>↘</span></a>
          <a class="button quiet" href="https://github.com/CarlSR9001/foundry" rel="noreferrer">View public core</a>
        </div>
        <div class="boundary-line">
          <span>Not AGI.</span><span>Not recursive self-improvement.</span><span>Bounded changes under explicit gates.</span>
        </div>
      </div>
      <div class="hero-orbit reveal" aria-label="Foundry authority graph">
        <svg viewBox="0 0 640 640" role="img">
          <defs>
            <linearGradient id="ring" x1="0" x2="1">
              <stop offset="0" stop-color="#55f0bb"/>
              <stop offset=".52" stop-color="#d4ff63"/>
              <stop offset="1" stop-color="#8b7bff"/>
            </linearGradient>
          </defs>
          <circle class="orbit orbit-a" cx="320" cy="320" r="250"/>
          <circle class="orbit orbit-b" cx="320" cy="320" r="178"/>
          <path class="orbit-flow" d="M320 70 A250 250 0 1 1 319 70"/>
        </svg>
        <div class="core"><small>FOUNDRY</small><strong>PASS<br>or<br>BLOCK</strong><span>no soft merge</span></div>
        <div class="satellite formal"><small>FORMAL</small><strong>SalienceLean</strong><span>what must be true</span></div>
        <div class="satellite empirical"><small>EMPIRICAL</small><strong>Whetstone</strong><span>what is actually true</span></div>
        <div class="satellite runtime"><small>RUNTIME</small><strong>Backplane</strong><span>what may execute</span></div>
      </div>
    </section>

    <section class="thesis shell reveal">
      <p class="section-index">01 / THE CONTROL PROBLEM</p>
      <div>
        <h2>A better score is not a deployment decision.</h2>
        <p>A candidate can win its target and still damage something you meant to retain. It can satisfy tests while violating an architectural invariant. It can pass both and still deploy a different artifact. Foundry binds those identities and preserves every veto through adoption.</p>
      </div>
    </section>

    <section class="loop-section" id="loop">
      <div class="shell">
        <div class="section-head reveal">
          <div><p class="section-index">02 / LIVE CONTROL SURFACE</p><h2>Walk the whole loop.</h2></div>
          <div class="scenario-tabs" role="group" aria-label="Choose evidence scenario">
            <button class="scenario active" data-scenario="blocked">Show BLOCK</button>
            <button class="scenario" data-scenario="passed">Show closure</button>
          </div>
        </div>
        <div class="lab reveal">
          <div class="lab-top">
            <div><span class="lab-label" id="scenario-label"></span><h3 id="scenario-name"></h3></div>
            <button id="run-loop" class="run-button"><span class="run-dot"></span> Run receipts</button>
          </div>
          <p id="scenario-summary" class="scenario-summary"></p>
          <div id="stage-track" class="stage-track" aria-live="polite"></div>
          <div class="receipt-panel">
            <div class="receipt-head">
              <span>SCENARIO SUMMARY / SEALED SOURCE</span>
              <span class="receipt-actions">
                <a href="https://github.com/CarlSR9001/foundry/tree/main/evidence/gpu_cycle_20260725" rel="noreferrer">open evidence ↗</a>
                <span id="receipt-hash"></span>
              </span>
            </div>
            <pre id="receipt-json"></pre>
          </div>
        </div>
      </div>
    </section>

    <section class="stack shell" id="stack">
      <div class="section-head reveal"><div><p class="section-index">03 / MODULAR BY DESIGN</p><h2>Four products. One governed stack.</h2></div></div>
      <div class="stack-grid">
        <article class="product reveal" data-color="cyan">
          <div class="product-no">01</div><p class="product-tag">EMPIRICAL AUTHORITY</p><h3>Whetstone</h3>
          <p>Adversarial, paired evaluation with retained probes and zero-regression vetoes. It decides whether measured behavior deserves promotion.</p>
          <a href="https://whetstone.cyberelf.link">Explore Whetstone ↗</a>
        </article>
        <article class="product reveal" data-color="violet">
          <div class="product-no">02</div><p class="product-tag">FORMAL AUTHORITY</p><h3>SalienceLean</h3>
          <p>Typed obligations compile through fixed Lean templates into deterministic proof receipts. It proves declared invariants—not arbitrary intelligence.</p>
          <a href="https://salience.cyberelf.link">Explore SalienceLean ↗</a>
        </article>
        <article class="product reveal" data-color="orange">
          <div class="product-no">03</div><p class="product-tag">RUNTIME AUTHORITY</p><h3>Backplane</h3>
          <p>Signed, tenant-scoped capability cards with explicit budgets, reversible activation, and execution receipts. Only admitted changes reach it.</p>
          <a href="https://backplane.cyberelf.link">Explore Backplane ↗</a>
        </article>
        <article class="product featured reveal" data-color="green">
          <div class="product-no">04</div><p class="product-tag">TRANSACTION AUTHORITY</p><h3>Foundry</h3>
          <p>Identity-binds the other authorities, refuses collapsed scores, authorizes deployment, and records the deployed candidate as the next baseline.</p>
          <span class="you-are-here">YOU ARE HERE</span>
        </article>
      </div>
    </section>

    <section class="boundary" id="boundary">
      <div class="shell boundary-grid">
        <div class="reveal">
          <p class="section-index">04 / CLAIM BOUNDARY</p>
          <h2>Improvement is a controlled transaction—not a mythology.</h2>
        </div>
        <div class="boundary-copy reveal">
          <p>Foundry does not claim autonomous general intelligence, unrestricted recursion, or proof that a model is “better” in every sense. It manages a narrower and operationally useful claim:</p>
          <blockquote>A specified intervention cleared specified formal and empirical gates, the same artifact executed under a governed runtime, and that deployment became the next explicit baseline.</blockquote>
          <div class="claims">
            <div><span>WE CAN SHOW</span><strong>lineage, vetoes, artifact identity, deployment, rollback</strong></div>
            <div><span>WE DO NOT CLAIM</span><strong>open-ended autonomy, universal correctness, AGI, RSI</strong></div>
          </div>
        </div>
      </div>
    </section>

    <section class="cta shell reveal">
      <p class="kicker">BUILD A CLOSED, AUDITABLE LOOP</p>
      <h2>Let the evidence decide<br>what gets to run.</h2>
      <a class="button primary" href="mailto:justin@cyberelf.link">justin@cyberelf.link <span>↗</span></a>
    </section>
  </main>

  <footer class="shell">
    <span>© 2026 CYBERELF LABS</span>
    <span>FOUNDRY / PUBLIC CORE</span>
    <a href="https://cyberelf.link">cyberelf.link</a>
  </footer>
`;

const stageTrack = document.querySelector<HTMLDivElement>("#stage-track")!;
const receiptJson = document.querySelector<HTMLPreElement>("#receipt-json")!;
const receiptHash = document.querySelector<HTMLSpanElement>("#receipt-hash")!;
const scenarioName = document.querySelector<HTMLElement>("#scenario-name")!;
const scenarioLabel = document.querySelector<HTMLElement>("#scenario-label")!;
const scenarioSummary = document.querySelector<HTMLElement>("#scenario-summary")!;
const runButton = document.querySelector<HTMLButtonElement>("#run-loop")!;
let activeScenario = "blocked";
let runToken = 0;

function renderScenario(key: string): void {
  const scenario = scenarios[key];
  activeScenario = key;
  runToken += 1;
  scenarioName.textContent = scenario.name;
  scenarioLabel.textContent = scenario.label;
  scenarioSummary.textContent = scenario.summary;
  stageTrack.innerHTML = scenario.stages
    .map(
      (stage, index) => `
        <article class="stage" data-verdict="WAIT" data-index="${index}">
          <div class="stage-line"><span></span></div>
          <div class="stage-order">${String(index + 1).padStart(2, "0")}</div>
          <p>${stage.eyebrow}</p><h4>${stage.title}</h4><div class="stage-verdict">WAIT</div>
          <span class="stage-metric">queued</span><small>${stage.detail}</small>
        </article>`
    )
    .join("");
  receiptJson.textContent = JSON.stringify(
    { status: "waiting", scenario: key, instruction: "Run receipts to evaluate" },
    null,
    2
  );
  receiptHash.textContent = "not issued";
  runButton.disabled = false;
  runButton.classList.remove("running");
}

async function runScenario(): Promise<void> {
  const scenario = scenarios[activeScenario];
  const token = ++runToken;
  const cards = [...stageTrack.querySelectorAll<HTMLElement>(".stage")];
  runButton.disabled = true;
  runButton.classList.add("running");
  for (let index = 0; index < cards.length; index += 1) {
    if (token !== runToken) return;
    const card = cards[index];
    const stage = scenario.stages[index];
    card.classList.add("active");
    await new Promise((resolve) => window.setTimeout(resolve, 430));
    card.dataset.verdict = stage.verdict;
    card.querySelector<HTMLElement>(".stage-verdict")!.textContent = stage.verdict;
    card.querySelector<HTMLElement>(".stage-metric")!.textContent = stage.metric;
    card.classList.remove("active");
    card.classList.add("settled");
  }
  if (token !== runToken) return;
  receiptJson.textContent = JSON.stringify(scenario.receipt, null, 2);
  receiptHash.textContent = `sha256:${scenario.sourceReceiptSha256.slice(0, 16)}…`;
  runButton.disabled = false;
  runButton.classList.remove("running");
}

document.querySelectorAll<HTMLButtonElement>(".scenario").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".scenario").forEach((item) => item.classList.remove("active"));
    button.classList.add("active");
    renderScenario(button.dataset.scenario || "blocked");
  });
});
runButton.addEventListener("click", runScenario);
renderScenario(activeScenario);

const observer = new IntersectionObserver(
  (entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) entry.target.classList.add("visible");
    });
  },
  { threshold: 0.14 }
);
document.querySelectorAll(".reveal").forEach((element) => observer.observe(element));
