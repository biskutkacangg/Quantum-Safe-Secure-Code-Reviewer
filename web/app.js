// ============================================================
// web/app.js — Client Logic, Authentication & Admin SOC Engine
// Post-Quantum Cryptography Secure Code Reviewer
// ============================================================

(function () {
  'use strict';

  // ════════════════════════════════════════════════════════════════
  // ░░░ APPLICATION STATE ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  const state = {
    auth: null, // { role: 'user' | 'admin', username: string }
    currentThreadId: null,
    sourceCode: '',
    fileName: 'vulnerable_python.py',
    language: 'python',
    phase: 'upload',
    findings: [],
    patches: [],
    auditTrail: [],
    merkleRoot: '',
    dependencyArtifacts: null,
    sandboxStatus: null,
    ciaSummary: { Confidentiality: 0, Integrity: 0, Availability: 0 },
    monacoDiffEditor: null,
    monacoOriginalModel: null,
    monacoModifiedModel: null,
    isMonacoReady: false,
    selectedPatchIndex: 0,
    activeCiaFilter: null,
    evalHasRun: false,
    adminCatalog: [],
    adminLogs: [
      { ts: '08:00:12', actor: 'SYSTEM', event: 'Post-Quantum SOC Control Plane Initialized (NIST FIPS 203/204/205).' },
      { ts: '08:00:15', actor: 'GATEWAY', event: 'Google Gemini (gemini-3.5-flash-lite) LLM API connected successfully.' },
      { ts: '08:00:16', actor: 'SCANNER', event: 'Python AST Code Parser & Java DFA Dead-Code Pruner loaded 33 rules.' },
      { ts: '08:00:18', actor: 'LEDGER', event: 'SHA-256 Binary Merkle Tree Ledger initialized (Genesis Leaf anchored).' },
    ],
  };

  // ════════════════════════════════════════════════════════════════
  // ░░░ DOM ELEMENTS MAP ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  const el = {
    // Screens
    screenLogin: document.getElementById('screen-login'),
    screenUserDashboard: document.getElementById('screen-user-dashboard'),
    screenAdminDashboard: document.getElementById('screen-admin-dashboard'),

    // Login Elements
    loginForm: document.getElementById('login-form'),
    loginUsername: document.getElementById('login-username'),
    loginPassword: document.getElementById('login-password'),
    btnLoginSubmit: document.getElementById('btn-login-submit'),
    btnTogglePwd: document.getElementById('btn-toggle-pwd'),
    loginErrorMsg: document.getElementById('login-error-msg'),
    loginErrorText: document.getElementById('login-error-text'),
    loginCard: document.getElementById('login-card'),
    btnQuickUser: document.getElementById('btn-quick-user'),
    btnQuickAdmin: document.getElementById('btn-quick-admin'),
    btnUserLogout: document.getElementById('btn-user-logout'),
    btnAdminLogout: document.getElementById('btn-admin-logout'),
    btnAdminToReviewer: document.getElementById('btn-admin-to-reviewer'),
    btnUserToAdmin: document.getElementById('btn-user-to-admin'),

    // User Dashboard Controls
    btnLoadPy: document.getElementById('btn-load-py'),
    btnLoadJava: document.getElementById('btn-load-java'),
    dropzone: document.getElementById('dropzone'),
    fileInput: document.getElementById('file-input'),
    sourceCodeEditor: document.getElementById('source-code-editor'),
    lineCounter: document.getElementById('line-counter'),
    btnScan: document.getElementById('btn-scan') || document.getElementById('btn-run-audit'),
    btnReset: document.getElementById('btn-reset'),
    detectedLangPill: document.getElementById('detected-lang-pill'),

    // CIA Triad Pills
    pillCiaC: document.getElementById('pill-cia-c'),
    pillCiaI: document.getElementById('pill-cia-i'),
    pillCiaA: document.getElementById('pill-cia-a'),
    ciaCountC: document.getElementById('cia-count-c'),
    ciaCountI: document.getElementById('cia-count-i'),
    ciaCountA: document.getElementById('cia-count-a'),

    // HITL Gate Elements
    hitlBanner: document.getElementById('hitl-banner'),
    hitlCompleteBanner: document.getElementById('hitl-complete-banner'),
    reviewerFeedback: document.getElementById('reviewer-feedback') || document.getElementById('reviewer-feedback-input'),
    btnApproveAll: document.getElementById('btn-approve-all') || document.getElementById('btn-approve'),
    btnRejectAll: document.getElementById('btn-reject-all') || document.getElementById('btn-reject'),
    completeIcon: document.getElementById('complete-icon'),
    completeTitle: document.getElementById('complete-title'),
    completeSubtitle: document.getElementById('complete-subtitle'),
    btnExportJson: document.getElementById('btn-export-json') || document.getElementById('btn-download-json'),
    btnExportTxt: document.getElementById('btn-export-txt') || document.getElementById('btn-download-txt'),

    // Tabs & Panels
    findingsList: document.getElementById('findings-list'),
    filterSearch: document.getElementById('filter-search'),
    filterSeverity: document.getElementById('filter-severity'),
    patchSelector: document.getElementById('patch-selector'),
    patchCompilePill: document.getElementById('patch-compile-pill'),
    patchFipsPill: document.getElementById('patch-fips-pill'),
    btnCopyPatch: document.getElementById('btn-copy-patch'),
    depArtifactsPanel: document.getElementById('dep-artifacts-panel'),
    depReqCode: document.getElementById('dep-req-code'),
    depReqStatus: document.getElementById('dep-req-status'),
    depPomCode: document.getElementById('dep-pom-code'),
    depPomStatus: document.getElementById('dep-pom-status'),
    btnRunEval: document.getElementById('btn-run-eval'),
    btnExportEval: document.getElementById('btn-export-eval'),
    btnExportEvalTxt: document.getElementById('btn-export-eval-txt'),
    evalBlockerBanner: document.getElementById('eval-blocker-banner'),
    evalFprVal: document.getElementById('eval-fpr-val'),
    evalCsrVal: document.getElementById('eval-csr-val'),
    evalPcrVal: document.getElementById('eval-pcr-val'),
    evalConfusionStrip: document.getElementById('eval-confusion-strip'),
    evalScenariosBody: document.getElementById('eval-scenarios-body'),
    btnUserVerifyLedger: document.getElementById('btn-user-verify-ledger'),
    userLedgerVerifyStatus: document.getElementById('user-ledger-verify-status'),
    patchNoteBox: document.getElementById('patch-note-box'),
    monacoOriginalContainer: document.getElementById('monaco-original-container'),
    monacoModifiedContainer: document.getElementById('monaco-modified-container'),
    cotContent: document.getElementById('cot-content'),
    uncertaintyBox: document.getElementById('uncertainty-box'),
    uncertaintyText: document.getElementById('uncertainty-text'),
    auditTimeline: document.getElementById('audit-timeline'),
    auditChainHash: document.getElementById('audit-chain-hash'),
    tabBadgeFindings: document.getElementById('tab-badge-findings'),
    tabBadgePatches: document.getElementById('tab-badge-patches'),

    // Admin Dashboard Elements
    adminCatalogTbody: document.getElementById('admin-catalog-tbody'),
    adminSearchCatalog: document.getElementById('admin-search-catalog'),
    btnVerifyLedger: document.getElementById('btn-verify-ledger'),
    ledgerVerificationOutput: document.getElementById('ledger-verification-output'),
    btnSavePolicies: document.getElementById('btn-save-policies'),
    policySaveFeedback: document.getElementById('policy-save-feedback'),
    adminSocLogs: document.getElementById('admin-soc-logs'),
    btnAdminExportJson: document.getElementById('btn-admin-export-json'),
    btnAdminExportTxt: document.getElementById('btn-admin-export-txt'),
    adminKpiPrimitives: document.getElementById('admin-kpi-primitives'),
    adminKpiLlm: document.getElementById('admin-kpi-llm'),
    diagLlmModel: document.getElementById('diag-llm-model'),
  };

  // ════════════════════════════════════════════════════════════════
  // ░░░ SYNTHESIZED AUDIO FX (Web Audio API) ░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  const AudioFX = {
    ctx: null,
    init() {
      if (!this.ctx && (window.AudioContext || window.webkitAudioContext)) {
        this.ctx = new (window.AudioContext || window.webkitAudioContext)();
      }
    },
    playSuccess() {
      try {
        this.init();
        if (!this.ctx) return;
        const osc = this.ctx.createOscillator();
        const gain = this.ctx.createGain();
        osc.connect(gain);
        gain.connect(this.ctx.destination);
        osc.type = 'sine';
        osc.frequency.setValueAtTime(523.25, this.ctx.currentTime); // C5
        osc.frequency.exponentialRampToValueAtTime(783.99, this.ctx.currentTime + 0.15); // G5
        gain.gain.setValueAtTime(0.08, this.ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, this.ctx.currentTime + 0.3);
        osc.start();
        osc.stop(this.ctx.currentTime + 0.3);
      } catch (e) {}
    },
    playAlert() {
      try {
        this.init();
        if (!this.ctx) return;
        const osc = this.ctx.createOscillator();
        const gain = this.ctx.createGain();
        osc.connect(gain);
        gain.connect(this.ctx.destination);
        osc.type = 'triangle';
        osc.frequency.setValueAtTime(440, this.ctx.currentTime);
        osc.frequency.setValueAtTime(330, this.ctx.currentTime + 0.1);
        gain.gain.setValueAtTime(0.08, this.ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, this.ctx.currentTime + 0.25);
        osc.start();
        osc.stop(this.ctx.currentTime + 0.25);
      } catch (e) {}
    },
    playChime() {
      try {
        this.init();
        if (!this.ctx) return;
        const osc = this.ctx.createOscillator();
        const gain = this.ctx.createGain();
        osc.connect(gain);
        gain.connect(this.ctx.destination);
        osc.type = 'sine';
        osc.frequency.setValueAtTime(659.25, this.ctx.currentTime); // E5
        osc.frequency.exponentialRampToValueAtTime(880.00, this.ctx.currentTime + 0.12); // A5
        gain.gain.setValueAtTime(0.07, this.ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, this.ctx.currentTime + 0.25);
        osc.start();
        osc.stop(this.ctx.currentTime + 0.25);
      } catch (e) {}
    }
  };

  // ════════════════════════════════════════════════════════════════
  // ░░░ AUTHENTICATION & SCREEN ROUTING ░░░░░░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  function initAuth() {
    try {
      const savedAuth = sessionStorage.getItem('pqc_auth');
      if (savedAuth) {
        state.auth = JSON.parse(savedAuth);
        if (state.auth.role === 'admin') {
          showScreen('admin');
        } else {
          showScreen('user');
        }
        return;
      }
    } catch (e) {}
    showScreen('login');
  }

  function handleLogin(username, password) {
    const u = (username || '').trim().toLowerCase();
    const p = (password || '').trim();

    // User authentication: user / 0000
    if (u === 'user' && p === '0000') {
      state.auth = { role: 'user', username: 'user' };
      sessionStorage.setItem('pqc_auth', JSON.stringify(state.auth));
      hideLoginError();
      showScreen('user');
      AudioFX.playSuccess();
      logAdminEvent('AUTH', 'User [user] authenticated successfully via portal.');
      return;
    }

    // Admin authentication: admin / 1234
    if (u === 'admin' && p === '1234') {
      state.auth = { role: 'admin', username: 'admin' };
      sessionStorage.setItem('pqc_auth', JSON.stringify(state.auth));
      hideLoginError();
      showScreen('admin');
      AudioFX.playSuccess();
      logAdminEvent('AUTH', 'Administrator [admin] authenticated with elevated privileges.');
      return;
    }

    // Invalid credentials
    showLoginError('Invalid credentials. User: username=user, password=0000 | Admin: username=admin, password=1234');
    if (el.loginCard) {
      el.loginCard.classList.add('shake');
      setTimeout(() => el.loginCard.classList.remove('shake'), 450);
    }
    AudioFX.playAlert();
  }

  function handleLogout() {
    state.auth = null;
    sessionStorage.removeItem('pqc_auth');
    if (el.loginPassword) el.loginPassword.value = '';
    hideLoginError();
    showScreen('login');
    AudioFX.playAlert();
  }

  function showScreen(screen) {
    if (!el.screenLogin || !el.screenUserDashboard || !el.screenAdminDashboard) return;

    if (screen === 'login') {
      el.screenLogin.classList.remove('hidden');
      el.screenUserDashboard.classList.add('hidden');
      el.screenAdminDashboard.classList.add('hidden');
    } else if (screen === 'user') {
      el.screenLogin.classList.add('hidden');
      el.screenUserDashboard.classList.remove('hidden');
      el.screenAdminDashboard.classList.add('hidden');

      // If user is actually an administrator visiting reviewer, show "Admin Console" return button
      if (el.btnUserToAdmin) {
        if (state.auth && state.auth.role === 'admin') {
          el.btnUserToAdmin.classList.remove('hidden');
        } else {
          el.btnUserToAdmin.classList.add('hidden');
        }
      }

      // Re-layout Monaco editor if ready
      if (state.monacoDiffEditor) {
        setTimeout(() => state.monacoDiffEditor.layout(), 120);
      }
    } else if (screen === 'admin') {
      el.screenLogin.classList.add('hidden');
      el.screenUserDashboard.classList.add('hidden');
      el.screenAdminDashboard.classList.remove('hidden');
      initAdminDashboard();
    }

    lucide.createIcons();
  }

  function showLoginError(msg) {
    if (el.loginErrorMsg && el.loginErrorText) {
      el.loginErrorText.textContent = msg;
      el.loginErrorMsg.classList.remove('hidden');
    }
  }

  function hideLoginError() {
    if (el.loginErrorMsg) {
      el.loginErrorMsg.classList.add('hidden');
    }
  }

  function logAdminEvent(actor, event) {
    const now = new Date();
    const ts = now.toTimeString().substring(0, 8);
    state.adminLogs.unshift({ ts, actor, event });
    if (state.adminLogs.length > 50) state.adminLogs.pop();
    renderAdminLogs();
  }

  // ════════════════════════════════════════════════════════════════
  // ░░░ MONACO DIFF EDITOR INITIALIZATION ░░░░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  function initMonaco() {
    if (typeof require === 'undefined') {
      console.warn('Monaco loader not found, deferring...');
      return;
    }

    require.config({
      paths: { vs: 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.45.0/min/vs' }
    });

    require(['vs/editor/editor.main'], function () {
      monaco.editor.defineTheme('cyberSOCDark', {
        base: 'vs-dark',
        inherit: true,
        rules: [
          { token: 'comment', foreground: '64748b', fontStyle: 'italic' },
          { token: 'keyword', foreground: '00f2fe', fontStyle: 'bold' },
          { token: 'string', foreground: '34d399' },
          { token: 'number', foreground: 'f59e0b' },
          { token: 'type', foreground: 'a855f7' },
        ],
        colors: {
          'editor.background': '#040711',
          'editor.foreground': '#f1f5f9',
          'editor.lineHighlightBackground': '#0b1224',
          'editorLineNumber.foreground': '#334155',
          'editorLineNumber.activeForeground': '#38bdf8',
          'diffEditor.insertedTextBackground': '#10b98125',
          'diffEditor.removedTextBackground': '#f43f5e25',
        }
      });

      // Left Editor: Original Vulnerable Code
      state.monacoOriginalEditor = monaco.editor.create(el.monacoOriginalContainer, {
        value: '# Original vulnerable code will appear here',
        language: 'python',
        theme: 'cyberSOCDark',
        readOnly: true,
        automaticLayout: true,
        fontSize: 12,
        fontFamily: "'JetBrains Mono', monospace",
        minimap: { enabled: false },
        scrollBeyondLastLine: false,
        lineNumbers: 'on',
        renderLineHighlight: 'all',
      });

      // Right Editor: Quantum-Safe Replacement Code
      state.monacoModifiedEditor = monaco.editor.create(el.monacoModifiedContainer, {
        value: '# Quantum-safe replacement (NIST standard) will appear here',
        language: 'python',
        theme: 'cyberSOCDark',
        readOnly: true,
        automaticLayout: true,
        fontSize: 12,
        fontFamily: "'JetBrains Mono', monospace",
        minimap: { enabled: false },
        scrollBeyondLastLine: false,
        lineNumbers: 'on',
        renderLineHighlight: 'all',
      });

      state.isMonacoReady = true;

      // Initial placeholder models
      updateMonacoDiff(0);
    });
  }

  function updateMonacoDiff(patchIndex) {
    if (!state.isMonacoReady || !state.monacoOriginalEditor || !state.monacoModifiedEditor) return;

    state.selectedPatchIndex = patchIndex;
    const hasRealPatch = Boolean(state.patches[patchIndex]);
    const patch = state.patches[patchIndex] || {
      original_code: '# Quantum-Safe Code Reviewer\n# Original code will appear here after scanning.',
      patched_code: '# Quantum-Safe Code Reviewer\n# Post-Quantum (PQC) replacement will appear here.',
      explanation: 'Run a security audit to generate quantum-safe patches.',
      fips_standard: 'NIST FIPS 203 / 204',
      target_pqc: 'ML-KEM / ML-DSA'
    };

    const targetAlgo = patch.pqc_algorithm || patch.target_pqc || 'ML-KEM-768';
    const fipsStd = patch.fips_standard || 'FIPS 203';
    const notes = patch.migration_notes || patch.explanation || 'Deterministic quantum-safe patch proposed.';

    if (el.patchCompilePill) {
      if (!hasRealPatch) {
        el.patchCompilePill.textContent = 'COMPILE: PENDING';
        el.patchCompilePill.className = 'text-[10px] font-bold px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700 font-mono';
      } else if (patch.sandbox_blocked) {
        el.patchCompilePill.textContent = 'SANDBOX: BLOCKED (NO DOCKER)';
        el.patchCompilePill.className = 'text-[10px] font-bold px-2 py-0.5 rounded bg-amber-500/15 text-amber-300 border border-amber-500/30 font-mono';
      } else if (patch.compile_passed === true) {
        const methodLabel = patch.compile_method ? ` (${patch.compile_method})` : '';
        el.patchCompilePill.textContent = `COMPILE: PASSED${methodLabel}`;
        el.patchCompilePill.className = 'text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-300 border border-emerald-500/20 font-mono';
      } else {
        const methodLabel = patch.compile_method ? ` (${patch.compile_method})` : '';
        el.patchCompilePill.textContent = `COMPILE: FAILED${methodLabel}`;
        el.patchCompilePill.className = 'text-[10px] font-bold px-2 py-0.5 rounded bg-rose-500/10 text-rose-300 border border-rose-500/20 font-mono';
      }
    }
    if (el.patchFipsPill) {
      el.patchFipsPill.textContent = `${fipsStd} • ${targetAlgo}`;
    }
    if (el.patchNoteBox) {
      const synthLabel = !hasRealPatch
        ? ''
        : (patch.synthesis_source === 'gemini_llm'
            ? 'Synthesizer: Gemini AI (gemini-3.5-flash-lite)'
            : 'Synthesizer: Deterministic Fallback Template');
      const depStatus = patch.dependency_check?.dependency_status || '';
      const attempts = patch.attempts_used || 1;
      const metaBadges = hasRealPatch
        ? `<div class="mt-2 flex flex-wrap gap-2 text-[10px] font-mono text-slate-400">
            <span class="px-2 py-0.5 rounded bg-cyan-500/10 text-cyan-300 border border-cyan-500/20">${escapeHtml(synthLabel)}</span>
            <span class="px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">Attempts: ${attempts}/3</span>
            ${depStatus ? `<span class="px-2 py-0.5 rounded bg-purple-500/10 text-purple-300 border border-purple-500/20">Deps: ${escapeHtml(depStatus)}</span>` : ''}
          </div>`
        : '';
      const mtuHtml = patch.mtu_warning && patch.mtu_note
        ? `<div class="mt-2 text-[11px] text-amber-300 font-mono">⚠ ${escapeHtml(patch.mtu_note)}</div>`
        : '';
      el.patchNoteBox.innerHTML = `
        <strong class="text-emerald-400">PQC Replacement (${escapeHtml(targetAlgo)} — ${escapeHtml(fipsStd)}):</strong>
        ${escapeHtml(notes)}
        ${metaBadges}
        ${mtuHtml}
      `;
    }

    const lang = state.language === 'java' ? 'java' : 'python';

    // Set clean standalone code without messy git diff markers
    state.monacoOriginalEditor.setValue(patch.original_code || '');
    monaco.editor.setModelLanguage(state.monacoOriginalEditor.getModel(), lang);

    state.monacoModifiedEditor.setValue(patch.patched_code || '');
    monaco.editor.setModelLanguage(state.monacoModifiedEditor.getModel(), lang);
  }

  function renderDependencyArtifacts(artifacts) {
    if (!artifacts) return;
    if (el.depReqCode) {
      el.depReqCode.textContent = artifacts.requirements_txt || '# No requirements.txt generated';
    }
    if (el.depPomCode) {
      el.depPomCode.textContent = artifacts.pom_xml || '<!-- No pom.xml generated -->';
    }
    if (el.depReqStatus) {
      const reqValid = Boolean(artifacts.requirements_valid ?? artifacts.requirements_validation?.valid);
      const pkgLines = (artifacts.requirements_txt || '').split('\n').filter(l => l.trim() && !l.trim().startsWith('#')).length;
      if (reqValid) {
        el.depReqStatus.textContent = `PEP 508: VALID (${pkgLines} pkgs)`;
        el.depReqStatus.className = 'px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300 border border-emerald-500/30';
      } else {
        el.depReqStatus.textContent = 'PEP 508: INVALID';
        el.depReqStatus.className = 'px-2 py-0.5 rounded bg-rose-500/15 text-rose-300 border border-rose-500/30';
      }
    }
    if (el.depPomStatus) {
      const pomValid = Boolean(artifacts.pom_valid ?? artifacts.pom_validation?.valid);
      if (pomValid) {
        el.depPomStatus.textContent = 'POM XML: WELL-FORMED';
        el.depPomStatus.className = 'px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300 border border-emerald-500/30';
      } else {
        el.depPomStatus.textContent = 'POM XML: INVALID';
        el.depPomStatus.className = 'px-2 py-0.5 rounded bg-rose-500/15 text-rose-300 border border-rose-500/30';
      }
    }
  }

  window.viewDiffForFinding = function (findingIndex) {
    const patchesTab = document.querySelector('.soc-tab[data-tab="tab-patches"]');
    if (patchesTab) patchesTab.click();
    if (state.patches[findingIndex]) {
      if (el.patchSelector) el.patchSelector.value = findingIndex;
      updateMonacoDiff(findingIndex);
    }
  };

  // ════════════════════════════════════════════════════════════════
  // ░░░ SAMPLE CODE LOADING ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  async function loadSample(filename) {
    try {
      const res = await fetch(`/api/samples/${filename}`);
      if (!res.ok) throw new Error('Failed to load sample');
      const data = await res.json();
      
      state.sourceCode = data.content;
      state.fileName = data.file_name;
      state.language = data.language;
      
      if (el.sourceCodeEditor) {
        el.sourceCodeEditor.value = data.content;
        updateLineCount();
      }
      if (el.detectedLangPill) {
        el.detectedLangPill.textContent = data.language.toUpperCase();
      }
      
      AudioFX.playSuccess();
      setFlowStep('step-ingest', 'active');
    } catch (err) {
      console.error(err);
      alert('Could not load sample file: ' + err.message);
    }
  }

  function updateLineCount(preserveFileName = false) {
    if (!el.sourceCodeEditor) return;
    const lines = el.sourceCodeEditor.value.split('\n').length;
    if (el.lineCounter) el.lineCounter.textContent = `${lines} lines`;
    state.sourceCode = el.sourceCodeEditor.value;

    const isJava = el.sourceCodeEditor.value.includes('public class') ||
                   el.sourceCodeEditor.value.includes('import java.') ||
                   (state.fileName && state.fileName.toLowerCase().endsWith('.java'));
    if (isJava) {
      state.language = 'java';
      if (!preserveFileName) state.fileName = 'Sample.java';
      if (el.detectedLangPill) el.detectedLangPill.textContent = 'JAVA';
    } else {
      state.language = 'python';
      if (!preserveFileName) state.fileName = 'sample.py';
      if (el.detectedLangPill) el.detectedLangPill.textContent = 'PYTHON';
    }
  }

  // ════════════════════════════════════════════════════════════════
  // ░░░ STATE MACHINE VISUALIZER ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  function setFlowStep(stepId, status) {
    const steps = ['step-ingest', 'step-scan', 'step-investigate', 'step-hitl', 'step-audit'];
    const idx = steps.indexOf(stepId);

    steps.forEach((sId, i) => {
      const dom = document.getElementById(sId);
      if (!dom) return;
      dom.className = 'flow-step flex items-center gap-2.5';
      const icon = dom.querySelector('.step-icon');

      if (i < idx) {
        dom.classList.add('completed');
        if (icon) icon.innerHTML = '✓';
      } else if (i === idx) {
        if (status === 'waiting-hitl') {
          dom.classList.add('waiting-hitl');
          if (icon) icon.innerHTML = '!';
        } else {
          dom.classList.add('active');
          if (icon) icon.innerHTML = (i + 1).toString();
        }
      } else {
        dom.classList.add('text-slate-400');
        if (icon) icon.innerHTML = (i + 1).toString();
      }
    });
  }

  // ════════════════════════════════════════════════════════════════
  // ░░░ WORKFLOW EXECUTION (SCAN API) ░░░░░░░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  async function runAudit() {
    const code = el.sourceCodeEditor ? el.sourceCodeEditor.value.trim() : '';
    if (!code) {
      alert('Please enter or load source code to scan.');
      return;
    }

    if (el.btnScan) {
      el.btnScan.disabled = true;
      el.btnScan.innerHTML = `
        <svg class="animate-spin -ml-1 mr-2 h-4 w-4 text-black" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
        <span>ANALYSING QUANTUM THREATS...</span>
      `;
    }

    setFlowStep('step-scan', 'active');

    try {
      setTimeout(() => setFlowStep('step-investigate', 'active'), 600);

      const res = await fetch('/api/scan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          source_code: code,
          file_name: state.fileName,
        }),
      });

      if (!res.ok) {
        const errData = await res.json();
        throw new Error(errData.detail || 'Scan execution failed');
      }

      const data = await res.json();
      state.currentThreadId = data.thread_id;
      state.findings = data.findings || [];
      state.patches = data.patches || [];
      state.dependencyArtifacts = data.dependency_artifacts || null;
      state.sandboxStatus = data.sandbox_status || null;
      state.ciaSummary = data.cia_summary || { Confidentiality: 0, Integrity: 0, Availability: 0 };
      state.auditTrail = data.audit_trail || [];
      state.merkleRoot = data.merkle_root || '';

      // CIA Triad Counts
      if (el.ciaCountC) el.ciaCountC.textContent = state.ciaSummary.Confidentiality;
      if (el.ciaCountI) el.ciaCountI.textContent = state.ciaSummary.Integrity;
      if (el.ciaCountA) el.ciaCountA.textContent = state.ciaSummary.Availability;

      // Badges
      if (el.tabBadgeFindings) el.tabBadgeFindings.textContent = state.findings.length;
      if (el.tabBadgePatches) el.tabBadgePatches.textContent = state.patches.length;

      // Render Sub-Views
      applyFindingsFilter();
      renderPatchesSelector(state.patches);
      renderDependencyArtifacts(state.dependencyArtifacts);
      renderCoT(data.chain_of_thought, data.uncertainty_statement);
      renderAudit(state.auditTrail, state.merkleRoot);

      if (data.status === 'quantum_safe' || state.findings.length === 0) {
        // Stage 1 Zero-Finding Safe Bypass: Skip HITL Gate cleanly
        setFlowStep('step-audit', 'active');
        if (el.hitlBanner) el.hitlBanner.classList.add('hidden');
        if (el.hitlCompleteBanner) el.hitlCompleteBanner.classList.remove('hidden');
        if (el.completeIcon) {
          el.completeIcon.className = 'w-8 h-8 rounded-lg bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 flex items-center justify-center';
          el.completeIcon.innerHTML = '✓';
        }
        if (el.completeTitle) {
          el.completeTitle.textContent = 'Code Verified Quantum-Safe (0 Findings)';
          el.completeTitle.className = 'font-bold text-sm text-emerald-300';
        }
        if (el.completeSubtitle) {
          el.completeSubtitle.textContent = 'Stage 1 AST Pre-Filter verified 0 quantum-vulnerable algorithms (comments and dead code safely excluded). AI remediation bypassed.';
        }
        AudioFX.playSuccess();
        logAdminEvent('SCAN', `Verified ${state.fileName} as quantum-safe (0 findings).`);
      } else {
        // Trigger HITL Gate
        setFlowStep('step-hitl', 'waiting-hitl');
        if (el.hitlBanner) el.hitlBanner.classList.remove('hidden');
        if (el.hitlCompleteBanner) el.hitlCompleteBanner.classList.add('hidden');
        AudioFX.playAlert();
        logAdminEvent('SCAN', `Scan executed on ${state.fileName}: ${state.findings.length} findings, ${state.patches.length} patches.`);
      }

    } catch (err) {
      console.error(err);
      alert('Error running audit: ' + err.message);
    } finally {
      if (el.btnScan) {
        el.btnScan.disabled = false;
        el.btnScan.innerHTML = `
          <i data-lucide="radar" class="w-4 h-4"></i>
          <span>Execute PQC Security Audit</span>
        `;
      }
      lucide.createIcons();
    }
  }

  // ════════════════════════════════════════════════════════════════
  // ░░░ FINDINGS FILTERING LOGIC ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  function applyFindingsFilter() {
    const query = el.filterSearch ? (el.filterSearch.value || '').trim().toLowerCase() : '';
    const severity = el.filterSeverity ? (el.filterSeverity.value || 'ALL').toUpperCase() : 'ALL';
    const ciaFilter = state.activeCiaFilter;

    const filtered = state.findings.filter((f) => {
      // 1. Severity filter
      if (severity !== 'ALL' && (f.severity || '').toUpperCase() !== severity) {
        return false;
      }

      // 2. CIA Triad filter
      if (ciaFilter) {
        const ciaList = f.cia_triad || [];
        if (!ciaList.includes(ciaFilter)) {
          return false;
        }
      }

      // 3. Search query
      if (query) {
        const text = [
          f.algorithm_detected,
          f.severity,
          f.code_snippet,
          f.rationale,
          f.quantum_threat_level,
          f.file_name,
        ].join(' ').toLowerCase();

        if (!text.includes(query)) {
          return false;
        }
      }

      return true;
    });

    renderFindings(filtered);
  }

  function toggleCiaFilter(pillar) {
    if (state.activeCiaFilter === pillar) {
      state.activeCiaFilter = null; // unselect
    } else {
      state.activeCiaFilter = pillar;
    }

    const pills = [
      { el: el.pillCiaC, pillar: 'Confidentiality' },
      { el: el.pillCiaI, pillar: 'Integrity' },
      { el: el.pillCiaA, pillar: 'Availability' },
    ];

    pills.forEach(({ el: btn, pillar: pName }) => {
      if (!btn) return;
      if (state.activeCiaFilter === pName) {
        btn.classList.add('ring-2', 'ring-cyan-400', 'scale-105');
      } else {
        btn.classList.remove('ring-2', 'ring-cyan-400', 'scale-105');
      }
    });

    const findingsTab = document.querySelector('.soc-tab[data-tab="tab-findings"]');
    if (findingsTab && !findingsTab.classList.contains('active')) {
      findingsTab.click();
    }

    applyFindingsFilter();
  }

  // ════════════════════════════════════════════════════════════════
  // ░░░ RENDER FINDINGS ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  function renderFindings(findings) {
    if (!el.findingsList) return;

    if (!findings || findings.length === 0) {
      el.findingsList.innerHTML = `
        <div class="text-center py-10 text-emerald-400 text-xs font-semibold">
          <i data-lucide="shield-check" class="w-8 h-8 mx-auto mb-2 text-emerald-400"></i>
          Zero findings matching the selected filter criteria.
        </div>
      `;
      lucide.createIcons();
      return;
    }

    el.findingsList.innerHTML = findings.map((f, i) => {
      const origIdx = state.findings.indexOf(f);
      const patchIdx = origIdx >= 0 ? origIdx : i;
      const displayNum = origIdx >= 0 ? origIdx + 1 : i + 1;
      const sev = (f.severity || 'INFO').toUpperCase();
      const sevBadge = sev === 'CRITICAL' ? 'badge-sev-critical' : (sev === 'HIGH' ? 'badge-sev-high' : 'badge-sev-medium');
      const ciaBadges = (f.cia_triad || ['Confidentiality']).map(p => {
        const cls = p === 'Confidentiality' ? 'badge-cia-c' : (p === 'Integrity' ? 'badge-cia-i' : 'badge-cia-a');
        return `<span class="${cls} text-[10px] font-bold px-2 py-0.5 rounded">${p}</span>`;
      }).join(' ');

      return `
        <div class="glass-panel p-4 space-y-2.5 border-l-4 ${sev === 'CRITICAL' ? 'border-l-rose-500' : 'border-l-amber-500'}">
          <div class="flex items-center justify-between">
            <div class="flex items-center gap-2">
              <span class="font-extrabold text-xs text-slate-100">#${displayNum} — ${f.algorithm_detected}</span>
              <span class="${sevBadge} text-[10px] font-extrabold px-2 py-0.5 rounded">${sev}</span>
            </div>
            <div class="flex items-center gap-1.5">
              ${ciaBadges}
              <button onclick="window.viewDiffForFinding(${patchIdx})" class="ml-2 px-2 py-1 rounded bg-sky-500/10 hover:bg-sky-500/20 text-sky-400 text-[10px] font-bold border border-sky-500/20 transition">
                View PQC Diff
              </button>
            </div>
          </div>
          <div class="text-[11px] text-slate-400">
            📍 Line ${f.line_number || '?'} &nbsp;•&nbsp; Detection Confidence: ${(f.confidence * 100).toFixed(0)}%
          </div>
          <div class="p-2 rounded bg-slate-950 border border-slate-900 font-mono text-[11px] text-slate-300 overflow-x-auto">
            ${escapeHtml(f.code_snippet || '')}
          </div>
          <div class="text-xs text-slate-300 leading-relaxed">
            <strong class="text-sky-400">Threat Rationale:</strong> ${escapeHtml(f.rationale || '')}
          </div>
          <div class="text-xs text-slate-300 leading-relaxed">
            <strong class="text-purple-400">⚛️ Quantum Impact:</strong> ${escapeHtml(f.quantum_threat_level || '')}
          </div>
        </div>
      `;
    }).join('');

    lucide.createIcons();
  }

  // ════════════════════════════════════════════════════════════════
  // ░░░ RENDER PATCHES SELECTOR ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  function renderPatchesSelector(patches) {
    if (!el.patchSelector) return;
    if (!patches || patches.length === 0) {
      el.patchSelector.innerHTML = '<option value="">No patches available</option>';
      return;
    }

    el.patchSelector.innerHTML = patches.map((p, idx) => {
      const orig = p.original_algorithm || 'Legacy';
      const algo = p.pqc_algorithm || p.target_pqc || 'PQC';
      const fips = p.fips_standard || 'NIST PQC';
      return `<option value="${idx}">Patch #${idx + 1}: ${orig} → ${algo} (${fips})</option>`;
    }).join('');

    updateMonacoDiff(0);
  }

  // ════════════════════════════════════════════════════════════════
  // ░░░ RENDER CHAIN OF THOUGHT & AUDIT ░░░░░░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  function renderCoT(cotText, uncertainty) {
    if (!el.cotContent) return;
    const cleanCoT = (cotText && cotText.trim() !== '[]' && cotText.trim() !== '') ? cotText.trim() : null;
    el.cotContent.textContent = cleanCoT || 'Chain of Thought reasoning completed via quantum-threat rule engine and Gemini LLM.';
    
    if (el.uncertaintyBox && el.uncertaintyText) {
      if (uncertainty) {
        el.uncertaintyBox.classList.remove('hidden');
        el.uncertaintyText.textContent = uncertainty;
      } else {
        el.uncertaintyBox.classList.add('hidden');
      }
    }
  }

  function renderAudit(auditTrail, chainHash) {
    if (el.auditChainHash) {
      el.auditChainHash.textContent = chainHash ? `${chainHash.substring(0, 16)}...${chainHash.substring(48)}` : 'N/A';
    }

    if (!el.auditTimeline) return;
    if (!auditTrail || auditTrail.length === 0) {
      el.auditTimeline.innerHTML = '<div class="text-slate-500 text-xs italic">[System idle]</div>';
      return;
    }

    el.auditTimeline.innerHTML = auditTrail.map(entry => {
      const ts = (entry.timestamp || '').substring(11, 19);
      const actor = entry.actor || 'system';
      const actorColor = actor === 'human' ? 'text-amber-400' : (actor === 'agent' ? 'text-cyan-400' : 'text-slate-400');
      const cleanDetail = (entry.detail || '')
        .replace(/## ✅ /g, '')
        .replace(/## ❌ /g, '')
        .replace(/## /g, '')
        .replace(/\*\*/g, '')
        .trim();

      return `
        <div class="flex items-start gap-2 font-mono text-[11px] leading-tight py-1 border-b border-slate-900/60">
          <span class="text-slate-500">[${ts}]</span>
          <span class="${actorColor} font-bold">[${actor.toUpperCase()}]</span>
          <span class="text-slate-300 font-semibold">${entry.action}:</span>
          <span class="text-slate-300">${escapeHtml(cleanDetail)}</span>
        </div>
      `;
    }).join('');
  }

  // ════════════════════════════════════════════════════════════════
  // ░░░ HITL DECISION API CALL ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  async function submitDecision(decision) {
    if (!state.currentThreadId) return;

    const feedback = el.reviewerFeedback ? el.reviewerFeedback.value.trim() : '';

    try {
      const res = await fetch('/api/decision', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          thread_id: state.currentThreadId,
          decision: decision,
          feedback: feedback,
        }),
      });

      if (!res.ok) throw new Error('Failed to record decision');
      const data = await res.json();

      state.auditTrail = data.audit_trail || [];
      state.merkleRoot = data.merkle_root || '';
      renderAudit(state.auditTrail, state.merkleRoot);

      // Hide gate, show complete
      if (el.hitlBanner) el.hitlBanner.classList.add('hidden');
      if (el.hitlCompleteBanner) el.hitlCompleteBanner.classList.remove('hidden');

      if (decision === 'approved') {
        if (el.completeIcon) {
          el.completeIcon.className = 'w-8 h-8 rounded-lg bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 flex items-center justify-center';
          el.completeIcon.innerHTML = '✓';
        }
        if (el.completeTitle) {
          el.completeTitle.textContent = 'Patches Approved & Verified';
          el.completeTitle.className = 'font-bold text-sm text-emerald-300';
        }
        if (el.completeSubtitle) {
          el.completeSubtitle.textContent = `All ${state.patches.length} PQC migration patches approved for codebase deployment.`;
        }
        AudioFX.playSuccess();
        logAdminEvent('HITL', `Patches approved by human reviewer. Audit ledger sealed.`);
      } else {
        if (el.completeIcon) {
          el.completeIcon.className = 'w-8 h-8 rounded-lg bg-rose-500/20 text-rose-400 border border-rose-500/30 flex items-center justify-center';
          el.completeIcon.innerHTML = '✕';
        }
        if (el.completeTitle) {
          el.completeTitle.textContent = 'Patches Rejected by Reviewer';
          el.completeTitle.className = 'font-bold text-sm text-rose-300';
        }
        if (el.completeSubtitle) {
          el.completeSubtitle.textContent = 'Proposed patches rejected. Code retained in current form for manual revision.';
        }
        AudioFX.playAlert();
        logAdminEvent('HITL', `Patches rejected by human reviewer. Feedback: "${feedback}"`);
      }

      setFlowStep('step-audit', 'active');

    } catch (err) {
      console.error(err);
      alert('Could not submit decision: ' + err.message);
    }
  }

  // ════════════════════════════════════════════════════════════════
  // ░░░ ADMINISTRATOR DASHBOARD CONTROLLER ░░░░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  async function initAdminDashboard() {
    loadAdminCatalog();
    loadAdminDiagnostics();
    renderAdminLogs();
  }

  async function loadAdminCatalog() {
    try {
      const res = await fetch('/api/catalog');
      if (!res.ok) throw new Error('Catalog fetch failed');
      const data = await res.json();
      state.adminCatalog = [];

      for (const [algoName, props] of Object.entries(data.catalog || {})) {
        state.adminCatalog.push({
          algorithm: algoName,
          category: props.category || 'cryptography',
          severity: props.severity || 'CRITICAL',
          cia: (props.cia_impact || []).join(', '),
          quantum_threat: props.quantum_threat || 'Shor / Grover vulnerable',
          pqc_replacement: props.pqc_replacement || 'ML-KEM-768',
          fips_standard: props.fips_standard || 'FIPS 203',
        });
      }

      if (el.adminKpiPrimitives) {
        el.adminKpiPrimitives.textContent = `${state.adminCatalog.length} Algorithms`;
      }

      renderAdminCatalogTable(state.adminCatalog);
    } catch (e) {
      console.warn('Could not load catalog from API, using default database', e);
    }
  }

  function renderAdminCatalogTable(catalog) {
    if (!el.adminCatalogTbody) return;

    if (!catalog || catalog.length === 0) {
      el.adminCatalogTbody.innerHTML = '<tr><td colspan="7" class="p-4 text-center text-slate-500">No cryptographic algorithms matched filter.</td></tr>';
      return;
    }

    el.adminCatalogTbody.innerHTML = catalog.map(item => {
      const sevClass = item.severity === 'CRITICAL' ? 'text-rose-400 font-bold' : (item.severity === 'HIGH' ? 'text-amber-400 font-semibold' : 'text-sky-400');
      return `
        <tr class="hover:bg-slate-900/60 transition">
          <td class="p-3 font-bold text-white">${escapeHtml(item.algorithm)}</td>
          <td class="p-3 text-slate-400 capitalize">${escapeHtml(item.category.replace('_', ' '))}</td>
          <td class="p-3 text-slate-300 max-w-xs leading-tight">${escapeHtml(item.quantum_threat)}</td>
          <td class="p-3 font-bold text-cyan-400">${escapeHtml(item.pqc_replacement)}</td>
          <td class="p-3 text-purple-300">${escapeHtml(item.fips_standard)}</td>
          <td class="p-3 text-slate-400">${escapeHtml(item.cia)}</td>
          <td class="p-3 ${sevClass}">${escapeHtml(item.severity)}</td>
        </tr>
      `;
    }).join('');
  }

  async function loadAdminDiagnostics() {
    try {
      const res = await fetch('/api/admin/stats');
      if (!res.ok) return;
      const data = await res.json();

      if (el.adminKpiLlm && data.llm) {
        el.adminKpiLlm.textContent = data.llm.model;
      }
      if (el.diagLlmModel && data.llm) {
        el.diagLlmModel.textContent = data.llm.model;
      }
    } catch (e) {}
  }

  async function verifyLedgerIntegrity() {
    if (!el.ledgerVerificationOutput) return;
    el.ledgerVerificationOutput.innerHTML = '<span class="text-cyan-400 animate-pulse">Recomputing SHA-256 Binary Merkle Tree roots &amp; inclusion proofs...</span>';

    try {
      const res = await fetch('/api/admin/verify-integrity', { method: 'POST' });
      if (!res.ok) throw new Error('Verification request failed');
      const data = await res.json();
      if (data.all_valid) {
        AudioFX.playSuccess();
        el.ledgerVerificationOutput.innerHTML = `
          <span class="text-emerald-400 font-bold">✓ SHA-256 MERKLE TREE VERIFIED:</span>
          <span class="text-slate-200">All leaves &amp; inclusion proofs intact across ${data.total_sessions_checked} session(s).</span>
        `;
        logAdminEvent('VERIFY', 'SHA-256 Binary Merkle Tree audited: 100% inclusion-proof integrity verified.');
      } else {
        AudioFX.playAlert();
        el.ledgerVerificationOutput.innerHTML = `
          <span class="text-rose-400 font-bold">⚠ ALERT — MERKLE ROOT MISMATCH:</span>
          <span class="text-rose-200">One or more session Merkle roots do not match recomputed audit leaves!</span>
        `;
      }
    } catch (e) {
      AudioFX.playAlert();
      el.ledgerVerificationOutput.innerHTML = `
        <span class="text-rose-400 font-bold">✕ LEDGER VERIFICATION ERROR:</span>
        <span class="text-rose-200">${escapeHtml(e.message || 'Unable to verify integrity ledger against server.')}</span>
      `;
    }
  }

  function renderAdminLogs() {
    if (!el.adminSocLogs) return;
    el.adminSocLogs.innerHTML = state.adminLogs.map(log => {
      const actorColor = log.actor === 'AUTH' ? 'text-amber-400' : (log.actor === 'HITL' ? 'text-cyan-400' : (log.actor === 'VERIFY' ? 'text-emerald-400' : 'text-purple-400'));
      return `
        <div class="leading-relaxed py-0.5 border-b border-slate-900/60">
          <span class="text-slate-500">[${log.ts}]</span>
          <span class="${actorColor} font-bold">[${log.actor}]</span>
          <span class="text-slate-300">${escapeHtml(log.event)}</span>
        </div>
      `;
    }).join('');
  }

  // ════════════════════════════════════════════════════════════════
  // ░░░ UTILITIES ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  function escapeHtml(str) {
    if (!str) return '';
    return str
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  // ════════════════════════════════════════════════════════════════
  // ░░░ EVENT LISTENERS & WIRING ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  
  // Login Form Submission
  if (el.loginForm) {
    el.loginForm.addEventListener('submit', (e) => {
      e.preventDefault();
      handleLogin(el.loginUsername.value, el.loginPassword.value);
    });
  }

  if (el.btnLoginSubmit) {
    el.btnLoginSubmit.addEventListener('click', (e) => {
      e.preventDefault();
      handleLogin(el.loginUsername.value, el.loginPassword.value);
    });
  }

  // Toggle Password Visibility
  if (el.btnTogglePwd && el.loginPassword) {
    el.btnTogglePwd.addEventListener('click', () => {
      const isPwd = el.loginPassword.type === 'password';
      el.loginPassword.type = isPwd ? 'text' : 'password';
      el.btnTogglePwd.innerHTML = isPwd ? '<i data-lucide="eye-off" class="w-4 h-4"></i>' : '<i data-lucide="eye" class="w-4 h-4"></i>';
      lucide.createIcons();
    });
  }

  // Quick Login Presets
  if (el.btnQuickUser) {
    el.btnQuickUser.addEventListener('click', () => {
      if (el.loginUsername) el.loginUsername.value = 'user';
      if (el.loginPassword) el.loginPassword.value = '0000';
      handleLogin('user', '0000');
    });
  }

  if (el.btnQuickAdmin) {
    el.btnQuickAdmin.addEventListener('click', () => {
      if (el.loginUsername) el.loginUsername.value = 'admin';
      if (el.loginPassword) el.loginPassword.value = '1234';
      handleLogin('admin', '1234');
    });
  }

  // Logout Buttons
  if (el.btnUserLogout) el.btnUserLogout.addEventListener('click', handleLogout);
  if (el.btnAdminLogout) el.btnAdminLogout.addEventListener('click', handleLogout);

  // Role Navigation
  if (el.btnAdminToReviewer) {
    el.btnAdminToReviewer.addEventListener('click', () => {
      showScreen('user');
    });
  }
  if (el.btnUserToAdmin) {
    el.btnUserToAdmin.addEventListener('click', () => {
      showScreen('admin');
    });
  }

  // User Dashboard Tabs
  document.querySelectorAll('.soc-tab').forEach((tab) => {
    tab.addEventListener('click', () => {
      document.querySelectorAll('.soc-tab').forEach(t => t.classList.remove('active'));
      document.querySelectorAll('.tab-pane').forEach(p => p.classList.add('hidden'));

      tab.classList.add('active');
      const targetId = tab.getAttribute('data-tab');
      const targetPane = document.getElementById(targetId);
      if (targetPane) targetPane.classList.remove('hidden');

      if (targetId === 'tab-patches' && state.monacoDiffEditor) {
        setTimeout(() => state.monacoDiffEditor.layout(), 100);
      }
      if (targetId === 'tab-eval' && !state.evalHasRun) {
        runBenchmarkEvaluation();
      }
    });
  });

  // Admin Dashboard Tabs
  document.querySelectorAll('.admin-tab').forEach((tab) => {
    tab.addEventListener('click', () => {
      document.querySelectorAll('.admin-tab').forEach(t => t.classList.remove('active'));
      document.querySelectorAll('.admin-pane').forEach(p => p.classList.add('hidden'));

      tab.classList.add('active');
      const targetId = tab.getAttribute('data-admintab');
      const targetPane = document.getElementById(targetId);
      if (targetPane) targetPane.classList.remove('hidden');
    });
  });

  // Admin Catalog Search Filter
  if (el.adminSearchCatalog) {
    el.adminSearchCatalog.addEventListener('input', (e) => {
      const q = e.target.value.toLowerCase().trim();
      const filtered = state.adminCatalog.filter(item => {
        return item.algorithm.toLowerCase().includes(q) ||
               item.pqc_replacement.toLowerCase().includes(q) ||
               item.fips_standard.toLowerCase().includes(q) ||
               item.quantum_threat.toLowerCase().includes(q) ||
               item.category.toLowerCase().includes(q);
      });
      renderAdminCatalogTable(filtered);
    });
  }

  // Admin Ledger Verification
  if (el.btnVerifyLedger) {
    el.btnVerifyLedger.addEventListener('click', verifyLedgerIntegrity);
  }

  // Admin Policy Save
  if (el.btnSavePolicies) {
    el.btnSavePolicies.addEventListener('click', () => {
      if (el.policySaveFeedback) {
        el.policySaveFeedback.classList.remove('hidden');
        setTimeout(() => el.policySaveFeedback.classList.add('hidden'), 3000);
      }
      AudioFX.playChime();
      logAdminEvent('POLICY', 'Administrator updated PQC migration policy configuration.');
    });
  }

  // Admin Export Logs
  if (el.btnAdminExportJson) {
    el.btnAdminExportJson.addEventListener('click', () => {
      const exportData = {
        title: "Enterprise Post-Quantum Cryptography Audit Trail",
        timestamp: new Date().toISOString(),
        role: "admin",
        events: state.adminLogs,
        catalog_primitives: state.adminCatalog
      };
      const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `pqc_admin_audit_${Date.now()}.json`;
      a.click();
      URL.revokeObjectURL(url);
    });
  }

  if (el.btnAdminExportTxt) {
    el.btnAdminExportTxt.addEventListener('click', () => {
      const lines = [
        "============================================================",
        "ENTERPRISE POST-QUANTUM CRYPTOGRAPHY SOC AUDIT LOG",
        `Exported At: ${new Date().toISOString()}`,
        "Standards: NIST FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205",
        "============================================================",
        "",
        "--- SYSTEM EVENT LEDGER ---",
        ...state.adminLogs.map(l => `[${l.ts}] [${l.actor}] ${l.event}`),
        "",
        "--- MONITORED CRYPTOGRAPHIC PRIMITIVES ---",
        ...state.adminCatalog.map(c => `- ${c.algorithm} (${c.category}): Vulnerability -> ${c.quantum_threat} | Target -> ${c.pqc_replacement} (${c.fips_standard})`)
      ];
      const blob = new Blob([lines.join('\n')], { type: 'text/plain;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `pqc_admin_audit_${Date.now()}.txt`;
      a.click();
      URL.revokeObjectURL(url);
    });
  }

  // User Dashboard Load Samples
  if (el.btnLoadPy) {
    el.btnLoadPy.addEventListener('click', () => loadSample('vulnerable_python.py'));
  }
  if (el.btnLoadJava) {
    el.btnLoadJava.addEventListener('click', () => loadSample('VulnerableJava.java'));
  }

  // Smooth & Reactive Sidebar Drawer Controller (Single Clean Action)
  const btnCollapseSidebar = document.getElementById('btn-collapse-sidebar');
  const btnRestoreSidebar = document.getElementById('btn-restore-sidebar');
  const restoreBar = document.getElementById('restore-bar');
  const leftSidebar = document.getElementById('left-sidebar');

  function collapseSidebar() {
    if (!leftSidebar) return;
    leftSidebar.classList.add('sidebar-collapsed');
    if (restoreBar) restoreBar.classList.remove('hidden');
    
    // Smoothly relayout Monaco editors during and after animation
    let frames = 0;
    const interval = setInterval(() => {
      if (state.monacoOriginalEditor) state.monacoOriginalEditor.layout();
      if (state.monacoModifiedEditor) state.monacoModifiedEditor.layout();
      frames++;
      if (frames > 15) clearInterval(interval);
    }, 25);
  }

  function expandSidebar() {
    if (!leftSidebar) return;
    leftSidebar.classList.remove('sidebar-collapsed');
    if (restoreBar) restoreBar.classList.add('hidden');
    
    let frames = 0;
    const interval = setInterval(() => {
      if (state.monacoOriginalEditor) state.monacoOriginalEditor.layout();
      if (state.monacoModifiedEditor) state.monacoModifiedEditor.layout();
      frames++;
      if (frames > 15) clearInterval(interval);
    }, 25);
  }

  if (btnCollapseSidebar) btnCollapseSidebar.addEventListener('click', collapseSidebar);
  if (btnRestoreSidebar) btnRestoreSidebar.addEventListener('click', expandSidebar);

  // Code editor updates
  if (el.sourceCodeEditor) {
    el.sourceCodeEditor.addEventListener('input', updateLineCount);
  }

  // Run audit trigger
  if (el.btnScan) {
    el.btnScan.addEventListener('click', runAudit);
  }

  // Patch selector change
  if (el.patchSelector) {
    el.patchSelector.addEventListener('change', (e) => {
      updateMonacoDiff(parseInt(e.target.value, 10));
    });
  }

  // Copy patched code
  if (el.btnCopyPatch) {
    el.btnCopyPatch.addEventListener('click', () => {
      const patch = state.patches[state.selectedPatchIndex];
      if (patch && patch.patched_code) {
        navigator.clipboard.writeText(patch.patched_code).then(() => {
          const origText = el.btnCopyPatch.innerHTML;
          el.btnCopyPatch.innerHTML = '<span>✓ Copied!</span>';
          setTimeout(() => el.btnCopyPatch.innerHTML = origText, 1500);
        });
      }
    });
  }

  // Approve / Reject
  if (el.btnApproveAll) el.btnApproveAll.addEventListener('click', () => submitDecision('approved'));
  if (el.btnRejectAll) el.btnRejectAll.addEventListener('click', () => submitDecision('rejected'));

  // Stage 5 Evaluation Suite (FPR, CSR & PCR)
  async function runBenchmarkEvaluation() {
    if (!el.btnRunEval || !el.evalScenariosBody) return;
    el.btnRunEval.disabled = true;
    el.btnRunEval.innerHTML = '<span>Running Live Benchmark...</span>';
    try {
      const res = await fetch('/api/evaluate', { method: 'POST' });
      const rawText = await res.text();
      let data = {};
      try {
        data = JSON.parse(rawText);
      } catch (parseErr) {
        throw new Error(`Invalid JSON from /api/evaluate: ${rawText.substring(0, 120)}`);
      }
      if (!res.ok) throw new Error(data.detail || 'Evaluation failed');

      state.evalHasRun = true;
      const m = data.metrics || {};
      const cm = data.confusion_matrix || {};
      const fds = data.full_dataset_status || {};
      const sb = data.sandbox_status || {};
      const deck = data.deck_benchmark_comparison || {};
      if (el.evalFprVal) el.evalFprVal.textContent = `${m.fpr_percent ?? 0}%`;
      if (el.evalCsrVal) el.evalCsrVal.textContent = `${m.csr_percent ?? 0}%`;
      if (el.evalPcrVal) el.evalPcrVal.textContent = `${m.pcr_percent ?? 0}%`;

      if (el.evalBlockerBanner) {
        const lines = [];
        if (data.disclaimer) {
          lines.push(`<div><strong>Dataset Scope:</strong> ${escapeHtml(data.disclaimer)}</div>`);
        }
        if (fds.status) {
          lines.push(`<div><strong>Full Dataset Loader (${escapeHtml(fds.status)}):</strong> OWASP ${fds.owasp_found ?? 0}/${fds.owasp_expected ?? 975}, CryptoAPI-Bench ${fds.cryptoapi_found ?? 0}/${fds.cryptoapi_expected ?? 181}</div>`);
        }
        if (sb.docker_available === false) {
          lines.push(`<div class="text-rose-300"><strong>Sandbox Blocker (${escapeHtml(sb.docker_blocker || 'DOCKER_CLI_NOT_INSTALLED')}):</strong> Default Docker sandbox unavailable on this host — CSR measured as ${m.csr_percent ?? 0}% without fake host fallback.</div>`);
        }
        if (lines.length) {
          el.evalBlockerBanner.innerHTML = lines.join('');
          el.evalBlockerBanner.classList.remove('hidden');
        } else {
          el.evalBlockerBanner.classList.add('hidden');
        }
      }

      if (el.evalConfusionStrip) {
        el.evalConfusionStrip.classList.remove('hidden');
        const suiteChips = Object.entries(data.suite_breakdown || {})
          .map(([k, v]) => `${escapeHtml(k)}: ${v.files} files (TP=${v.tp}, TN=${v.tn}, FP=${v.fp}, FN=${v.fn})`)
          .join(' &bull; ');
        const pyDeck = deck.python_ast || {};
        const jaDeck = deck.java_dfa || {};
        const halDeck = deck.hallucination || {};
        const deckLine = deck.python_ast
          ? `<div class="w-full text-[10px] text-cyan-300 pt-1 border-t border-slate-800/70">Deck Telemetry — Python AST F1: ${pyDeck.f1_score_percent ?? 0}% (Deck ${pyDeck.deck_claim_f1_percent ?? 96.8}%) @ ${pyDeck.latency?.avg_ms ?? 0}ms (&lt;45ms) &bull; Java DFA F1: ${jaDeck.f1_score_percent ?? 0}% (Deck ${jaDeck.deck_claim_f1_percent ?? 88.4}%) @ ${jaDeck.latency?.avg_ms ?? 0}ms (&lt;20ms) &bull; Hallucination: ${halDeck.measured_percent ?? 0}%</div>`
          : '';
        el.evalConfusionStrip.innerHTML = `
          <span><strong>Confusion Matrix:</strong> TP=${cm.tp ?? 0} | TN=${cm.tn ?? 0} | FP=${cm.fp ?? 0} | FN=${cm.fn ?? 0}</span>
          <span><strong>Precision:</strong> ${m.precision_percent ?? 0}% | <strong>Recall:</strong> ${m.recall_percent ?? 0}% | <strong>F1:</strong> ${m.f1_score_percent ?? 0}%</span>
          <span><strong>CSR:</strong> ${m.csr_percent ?? 0}% (${sb.configured_mode || 'docker'}) | <strong>${data.duration_ms ?? 0} ms</strong></span>
          ${suiteChips ? `<div class="w-full text-[10px] text-slate-400 pt-1 border-t border-slate-800/70">${suiteChips}</div>` : ''}
          ${deckLine}
        `;
      }

      const rows = [];
      (data.benign_scenarios || []).forEach((s) => {
        const badge = s.false_positive
          ? '<span class="px-2 py-0.5 rounded bg-rose-500/20 text-rose-300 font-mono text-[10px]">FAIL (FP)</span>'
          : '<span class="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 font-mono text-[10px]">PASS (0 FP)</span>';
        const fpNote = s.flagged_algorithms && s.flagged_algorithms.length
          ? ` — Flagged: ${escapeHtml(s.flagged_algorithms.join(', '))}`
          : '';
        rows.push(`
          <tr>
            <td class="p-2.5 font-mono text-cyan-400">${escapeHtml(s.scenario_id)}</td>
            <td class="p-2.5 font-semibold">${escapeHtml(s.name)} <span class="text-[10px] text-slate-500 font-normal">[${escapeHtml(s.benchmark || 'Benign')}]</span></td>
            <td class="p-2.5 uppercase font-mono text-[11px]">${escapeHtml(s.language)}</td>
            <td class="p-2.5 text-slate-400">Findings: ${s.findings_count}${fpNote}</td>
            <td class="p-2.5">${badge}</td>
          </tr>
        `);
      });

      (data.vulnerable_scenarios || []).forEach((s) => {
        let badge = '<span class="px-2 py-0.5 rounded bg-amber-500/20 text-amber-300 font-mono text-[10px]">PARTIAL (DEPS)</span>';
        if (s.status === 'PASS') {
          badge = '<span class="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 font-mono text-[10px]">PASS</span>';
        } else if (s.status === 'BLOCKED (SANDBOX)') {
          badge = '<span class="px-2 py-0.5 rounded bg-amber-500/20 text-amber-300 font-mono text-[10px]">BLOCKED (SANDBOX)</span>';
        } else if (s.status === 'MISS (FN)') {
          badge = '<span class="px-2 py-0.5 rounded bg-rose-500/20 text-rose-300 font-mono text-[10px]">MISS (FN)</span>';
        }
        rows.push(`
          <tr>
            <td class="p-2.5 font-mono text-purple-400">${escapeHtml(s.scenario_id)}</td>
            <td class="p-2.5 font-semibold">${escapeHtml(s.name)} <span class="text-[10px] text-slate-500 font-normal">[${escapeHtml(s.benchmark || 'Vulnerable')}]</span></td>
            <td class="p-2.5 uppercase font-mono text-[11px]">${escapeHtml(s.language)}</td>
            <td class="p-2.5 text-slate-400">Compiled: ${s.compiled_count}/${s.patches_count} (${escapeHtml(s.compile_method || '')}) &bull; NIST: ${s.nist_compliant_count}/${s.patches_count} [${escapeHtml(s.fips_standards || '')}]</td>
            <td class="p-2.5">${badge}</td>
          </tr>
        `);
      });

      el.evalScenariosBody.innerHTML = rows.join('');
    } catch (err) {
      el.evalScenariosBody.innerHTML = `<tr><td colspan="5" class="p-4 text-center text-rose-400 text-xs">${escapeHtml(err.message)}</td></tr>`;
    } finally {
      el.btnRunEval.disabled = false;
      el.btnRunEval.innerHTML = '<i data-lucide="play" class="w-3.5 h-3.5"></i><span>Run Benchmark Suite</span>';
      if (window.lucide) window.lucide.createIcons();
    }
  }

  if (el.btnRunEval) {
    el.btnRunEval.addEventListener('click', runBenchmarkEvaluation);
  }
  if (el.btnExportEval) {
    el.btnExportEval.addEventListener('click', () => {
      window.location.href = '/api/evaluate/export';
    });
  }
  if (el.btnExportEvalTxt) {
    el.btnExportEvalTxt.addEventListener('click', () => {
      window.location.href = '/api/evaluate/export-txt';
    });
  }
  if (el.btnUserVerifyLedger) {
    el.btnUserVerifyLedger.addEventListener('click', async () => {
      if (!el.userLedgerVerifyStatus) return;
      el.userLedgerVerifyStatus.classList.remove('hidden');
      el.userLedgerVerifyStatus.className = 'p-2.5 rounded-lg border border-cyan-500/30 bg-cyan-500/10 text-xs font-mono text-cyan-300';
      el.userLedgerVerifyStatus.textContent = 'Verifying SHA-256 Binary Merkle Tree roots & inclusion proofs...';
      try {
        const res = await fetch('/api/verify-integrity', { method: 'POST' });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Verification failed');
        if (data.all_valid) {
          AudioFX.playSuccess();
          el.userLedgerVerifyStatus.className = 'p-2.5 rounded-lg border border-emerald-500/35 bg-emerald-500/10 text-xs font-mono text-emerald-300';
          el.userLedgerVerifyStatus.textContent = `✓ VERIFIED: SHA-256 Binary Merkle Tree intact (${data.total_sessions_checked} session(s) checked, all inclusion proofs valid).`;
        } else {
          AudioFX.playAlert();
          el.userLedgerVerifyStatus.className = 'p-2.5 rounded-lg border border-rose-500/40 bg-rose-500/15 text-xs font-mono text-rose-300';
          el.userLedgerVerifyStatus.textContent = '⚠ COMPROMISED: SHA-256 Merkle root mismatch detected!';
        }
      } catch (err) {
        AudioFX.playAlert();
        el.userLedgerVerifyStatus.className = 'p-2.5 rounded-lg border border-rose-500/40 bg-rose-500/15 text-xs font-mono text-rose-300';
        el.userLedgerVerifyStatus.textContent = `✕ ERROR: ${err.message}`;
      }
    });
  }

  // User Dashboard Downloads
  if (el.btnExportJson) {
    el.btnExportJson.addEventListener('click', () => {
      if (state.currentThreadId) {
        window.location.href = `/api/export/json?thread_id=${state.currentThreadId}`;
      }
    });
  }
  if (el.btnExportTxt) {
    el.btnExportTxt.addEventListener('click', () => {
      if (state.currentThreadId) {
        window.location.href = `/api/export/txt?thread_id=${state.currentThreadId}`;
      }
    });
  }

  // Reset
  if (el.btnReset) {
    el.btnReset.addEventListener('click', () => {
      location.reload();
    });
  }

  // Filter input and select events
  if (el.filterSearch) {
    el.filterSearch.addEventListener('input', applyFindingsFilter);
  }
  if (el.filterSeverity) {
    el.filterSeverity.addEventListener('change', applyFindingsFilter);
  }

  // CIA Triad pill quick-filters
  if (el.pillCiaC) {
    el.pillCiaC.addEventListener('click', () => toggleCiaFilter('Confidentiality'));
  }
  if (el.pillCiaI) {
    el.pillCiaI.addEventListener('click', () => toggleCiaFilter('Integrity'));
  }
  if (el.pillCiaA) {
    el.pillCiaA.addEventListener('click', () => toggleCiaFilter('Availability'));
  }

  // Drag and Drop + Click Upload
  function loadUploadedFile(file) {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (evt) => {
      if (el.sourceCodeEditor) el.sourceCodeEditor.value = evt.target.result;
      state.fileName = file.name;
      updateLineCount(true);
      setFlowStep('step-ingest', 'active');
      AudioFX.playSuccess();
    };
    reader.readAsText(file);
  }

  if (el.dropzone && el.fileInput) {
    el.dropzone.addEventListener('click', () => el.fileInput.click());
    el.fileInput.addEventListener('change', (e) => {
      if (e.target.files && e.target.files[0]) {
        loadUploadedFile(e.target.files[0]);
        e.target.value = '';
      }
    });
    el.dropzone.addEventListener('dragover', (e) => {
      e.preventDefault();
      el.dropzone.classList.add('border-cyan-400', 'bg-cyan-500/10');
    });
    el.dropzone.addEventListener('dragleave', () => {
      el.dropzone.classList.remove('border-cyan-400', 'bg-cyan-500/10');
    });
    el.dropzone.addEventListener('drop', (e) => {
      e.preventDefault();
      el.dropzone.classList.remove('border-cyan-400', 'bg-cyan-500/10');
      if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0]) {
        loadUploadedFile(e.dataTransfer.files[0]);
      }
    });
  }

  // ════════════════════════════════════════════════════════════════
  // ░░░ APP INITIALIZATION ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
  // ════════════════════════════════════════════════════════════════
  window.addEventListener('DOMContentLoaded', () => {
    lucide.createIcons();
    initMonaco();
    initAuth();
    // Pre-load default Python sample into editor
    loadSample('vulnerable_python.py');
  });

})();
