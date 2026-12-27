// ==========================================================================
// RESUMIFY AI — DATABASE-BACKED BUILDER & LIVE CANVAS ENGINE
// ==========================================================================

let resumeData = {};
const resumeId = window.RESUME_ID;
let currentZoom = 1.0;
let autoSaveTimer = null;
let isSaving = false;
let pendingSave = false;

function getCsrfToken() {
  const meta = document.querySelector('meta[name="csrf-token"]');
  return meta ? meta.getAttribute('content') : '';
}

function toast(msg, type = 'info') {
  if (typeof window.showAppToast === 'function') {
    window.showAppToast(msg, type);
  }
}

document.addEventListener('DOMContentLoaded', () => {
  try {
    const rawData = document.getElementById('resume-data-json').textContent;
    resumeData = JSON.parse(rawData);
  } catch (e) {
    console.error('Failed to parse resume JSON data:', e);
    toast('Failed to load resume data. Please refresh.', 'danger');
  }

  initEventListeners();
  applyThemeToCanvas();
  renderPreview();
  updateEmptyStates();
  updateSummaryCounter();
});

function initEventListeners() {
  const builderForm = document.getElementById('builder-form');
  if (builderForm) {
    builderForm.addEventListener('input', () => {
      syncFormData();
      renderPreview();
      updateSummaryCounter();
      triggerAutoSave();
    });
  }

  const titleInput = document.getElementById('resume-title-input');
  const roleInput = document.getElementById('target-role-input');
  [titleInput, roleInput].forEach((el) => {
    if (el) {
      el.addEventListener('input', () => {
        syncFormData();
        renderPreview();
        triggerAutoSave();
      });
    }
  });

  document.querySelectorAll('input[name="template_id"]').forEach((radio) => {
    radio.addEventListener('change', (e) => {
      resumeData.template_id = e.target.value;
      applyThemeToCanvas();
      triggerAutoSave();
    });
  });

  const saveBtn = document.getElementById('btn-save-resume');
  if (saveBtn) {
    saveBtn.addEventListener('click', () => saveResume(false, null));
  }

  const savePdfBtn = document.getElementById('btn-save-pdf');
  if (savePdfBtn) {
    savePdfBtn.addEventListener('click', () => saveResume(false, 'pdf'));
  }

  const saveDocxBtn = document.getElementById('btn-save-docx');
  if (saveDocxBtn) {
    saveDocxBtn.addEventListener('click', () => saveResume(false, 'docx'));
  }

  const aiSummaryBtn = document.getElementById('btn-ai-summary');
  if (aiSummaryBtn) {
    aiSummaryBtn.addEventListener('click', generateAiSummary);
  }

  const historyToggle = document.getElementById('btn-toggle-ai-history');
  if (historyToggle) {
    historyToggle.addEventListener('click', toggleAiHistory);
  }

  // Ctrl+S / Cmd+S shortcut to save
  document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') {
      e.preventDefault();
      saveResume(false, null);
    }
  });
}

function updateSummaryCounter() {
  const input = document.getElementById('summary-input');
  const counter = document.getElementById('summary-char-count');
  if (input && counter) {
    counter.textContent = `${input.value.length}/2000`;
  }
}

function updateEmptyStates() {
  document.querySelectorAll('.section-empty-state[data-empty-for]').forEach((el) => {
    const listId = el.getAttribute('data-empty-for');
    const listEl = document.getElementById(listId);
    if (!listEl) return;
    const hasItems = listEl.querySelectorAll('.card').length > 0;
    el.classList.toggle('d-none', hasItems);
  });
}

// Tab Switching (explicit button ref, no implicit global event)
function switchSectionTab(tabId, btnEl) {
  document.querySelectorAll('.tab-panel').forEach((panel) => panel.classList.add('d-none'));
  const target = document.getElementById(tabId);
  if (target) target.classList.remove('d-none');

  document.querySelectorAll('.builder-nav-tabs .nav-link').forEach((btn) => btn.classList.remove('active'));
  if (btnEl) {
    btnEl.classList.add('active');
  }
}

// Mobile Edit / Live Preview Toggle (< 992px)
function switchMobileView(mode) {
  const formCol = document.getElementById('builder-form-column');
  const previewCol = document.getElementById('builder-preview-column');
  const editBtn = document.getElementById('mobile-toggle-edit');
  const previewBtn = document.getElementById('mobile-toggle-preview');
  if (!formCol || !previewCol) return;

  if (mode === 'preview') {
    syncFormData();
    renderPreview();
    formCol.classList.add('builder-mobile-hidden');
    previewCol.classList.remove('builder-mobile-hidden');
    if (editBtn) editBtn.classList.remove('active');
    if (previewBtn) previewBtn.classList.add('active');
  } else {
    previewCol.classList.add('builder-mobile-hidden');
    formCol.classList.remove('builder-mobile-hidden');
    if (previewBtn) previewBtn.classList.remove('active');
    if (editBtn) editBtn.classList.add('active');
  }
}

// Canvas Zoom
function adjustCanvasZoom(delta) {
  currentZoom = Math.min(Math.max(currentZoom + delta, 0.6), 1.4);
  const paper = document.getElementById('live-resume-paper');
  paper.style.transform = `scale(${currentZoom})`;
  document.getElementById('zoom-level-text').textContent = `${Math.round(currentZoom * 100)}%`;
}

// Theme Customization (persisted in database)
function applyThemeToCanvas() {
  const paper = document.getElementById('live-resume-paper');
  if (!paper) return;
  const tpl = resumeData.template_id || 'ats_classic';
  paper.classList.remove('template-modern', 'template-minimal');
  if (tpl === 'modern_clean') paper.classList.add('template-modern');
  if (tpl === 'minimal_clean') paper.classList.add('template-minimal');

  const accent = resumeData.accent_color || '#0f172a';
  paper.style.setProperty('--resume-accent', accent);
  const font = resumeData.font_family || "'Calibri', sans-serif";
  paper.style.setProperty('--resume-font', font);
  paper.style.fontFamily = font;
}

function setThemeAccent(colorHex, btnEl) {
  resumeData.accent_color = colorHex;
  document.querySelectorAll('.accent-swatch').forEach((b) => b.classList.remove('ring-active'));
  if (btnEl) btnEl.classList.add('ring-active');
  applyThemeToCanvas();
  triggerAutoSave();
}

function setThemeFont(fontFamily) {
  resumeData.font_family = fontFamily;
  applyThemeToCanvas();
  triggerAutoSave();
}

// Save Status Indicator
function setSaveStatus(state, message) {
  const indicator = document.getElementById('save-status-indicator');
  if (!indicator) return;
  const dot = indicator.querySelector('.pulse-dot');
  const text = document.getElementById('save-status-text');
  if (dot) {
    dot.className = 'pulse-dot ' + (state === 'saving' ? 'pulse-amber' : state === 'error' ? 'pulse-red' : 'pulse-green');
  }
  if (text) text.textContent = message;
}

function triggerAutoSave() {
  setSaveStatus('saving', 'Unsaved changes...');
  clearTimeout(autoSaveTimer);
  autoSaveTimer = setTimeout(() => {
    saveResume(true, null);
  }, 1000);
}

function syncFormData() {
  resumeData.title = (document.getElementById('resume-title-input')?.value || '').trim();
  resumeData.target_role = document.getElementById('target-role-input')?.value || '';
  resumeData.full_name = document.getElementById('full-name-input')?.value || '';
  resumeData.email = document.getElementById('email-input')?.value || '';
  resumeData.phone = document.getElementById('phone-input')?.value || '';
  resumeData.location = document.getElementById('location-input')?.value || '';
  resumeData.linkedin = document.getElementById('linkedin-input')?.value || '';
  resumeData.github = document.getElementById('github-input')?.value || '';
  resumeData.portfolio = document.getElementById('portfolio-input')?.value || '';
  resumeData.summary = document.getElementById('summary-input')?.value || '';

  const checkedTpl = document.querySelector('input[name="template_id"]:checked');
  if (checkedTpl) resumeData.template_id = checkedTpl.value;

  const fontSelect = document.getElementById('theme-font-select');
  if (fontSelect) resumeData.font_family = fontSelect.value;

  resumeData.sections = {
    education: gatherEducation(),
    skills: gatherSkills(),
    experience: gatherExperience(),
    projects: gatherProjects(),
    certifications: gatherCertifications(),
  };
}

function gatherEducation() {
  const items = [];
  document.querySelectorAll('.education-item-card').forEach((card) => {
    items.push({
      degree: card.querySelector('.edu-degree').value,
      institution: card.querySelector('.edu-inst').value,
      years: card.querySelector('.edu-years').value,
      grade: card.querySelector('.edu-grade').value,
      details: card.querySelector('.edu-details').value,
    });
  });
  return items;
}

function gatherSkills() {
  const items = [];
  document.querySelectorAll('.skills-item-card').forEach((card) => {
    items.push({
      category: card.querySelector('.skill-cat').value,
      items: card.querySelector('.skill-items').value,
    });
  });
  return items;
}

function gatherExperience() {
  const items = [];
  document.querySelectorAll('.experience-item-card').forEach((card) => {
    const bullets = [];
    card.querySelectorAll('.exp-bullet').forEach((b) => {
      if (b.value.trim()) bullets.push(b.value.trim());
    });
    items.push({
      role: card.querySelector('.exp-role').value,
      company: card.querySelector('.exp-company').value,
      duration: card.querySelector('.exp-duration').value,
      location: card.querySelector('.exp-location').value,
      bullets,
    });
  });
  return items;
}

function gatherProjects() {
  const items = [];
  document.querySelectorAll('.project-item-card').forEach((card) => {
    const bullets = [];
    card.querySelectorAll('.proj-bullet').forEach((b) => {
      if (b.value.trim()) bullets.push(b.value.trim());
    });
    items.push({
      name: card.querySelector('.proj-name').value,
      tools: card.querySelector('.proj-tools').value,
      link: card.querySelector('.proj-link').value,
      bullets,
    });
  });
  return items;
}

function gatherCertifications() {
  const items = [];
  document.querySelectorAll('.cert-item-card').forEach((card) => {
    items.push({
      name: card.querySelector('.cert-name').value,
      issuer: card.querySelector('.cert-issuer').value,
      year: card.querySelector('.cert-year').value,
    });
  });
  return items;
}

// Live Canvas Preview Renderer (mirrors backend PDF/DOCX strictly)
function renderPreview() {
  document.getElementById('pv-name').textContent = resumeData.full_name || 'YOUR NAME';
  const roleEl = document.getElementById('pv-role');
  roleEl.textContent = resumeData.target_role || '';
  roleEl.style.display = resumeData.target_role ? 'block' : 'none';

  const contactParts = [];
  ['email', 'phone', 'location', 'linkedin', 'github', 'portfolio'].forEach((field) => {
    if (resumeData[field] && resumeData[field].trim()) {
      contactParts.push(`<span>${escapeHtml(resumeData[field])}</span>`);
    }
  });
  document.getElementById('pv-contact').innerHTML = contactParts.join(' &bull; ');

  const summaryBlock = document.getElementById('pv-summary-block');
  const hasSummary = Boolean(resumeData.summary && resumeData.summary.trim());
  summaryBlock.style.display = hasSummary ? 'block' : 'none';
  document.getElementById('pv-summary').textContent = hasSummary ? resumeData.summary : '';

  const sections = resumeData.sections || {};

  // Skills
  const skillsList = (sections.skills || []).filter((s) => (s.category || '').trim() || (s.items || '').trim());
  document.getElementById('pv-skills-block').style.display = skillsList.length ? 'block' : 'none';
  document.getElementById('pv-skills-container').innerHTML = skillsList.map((s) => `
    <div class="mb-1">
      ${s.category ? `<strong>${escapeHtml(s.category)}:</strong> ` : ''}${escapeHtml(s.items || '')}
    </div>
  `).join('');

  // Education
  const eduList = (sections.education || []).filter((e) => e.degree || e.institution || e.years || e.grade || e.details);
  document.getElementById('pv-education-block').style.display = eduList.length ? 'block' : 'none';
  document.getElementById('pv-education-container').innerHTML = eduList.map((e) => `
    <div class="mb-2">
      <div class="resume-row-head">
        <span class="resume-item-title">${escapeHtml(e.degree || '')}</span>
        <span class="text-secondary small">${escapeHtml(e.years || '')}</span>
      </div>
      <div class="resume-item-sub">${escapeHtml(e.institution || '')}${e.grade ? ` &bull; Grade: ${escapeHtml(e.grade)}` : ''}</div>
      ${e.details ? `<div class="small text-secondary mt-1">${escapeHtml(e.details)}</div>` : ''}
    </div>
  `).join('');

  // Experience
  const expList = (sections.experience || []).filter((exp) => exp.role || exp.company || exp.duration || exp.location || (exp.bullets && exp.bullets.length));
  document.getElementById('pv-experience-block').style.display = expList.length ? 'block' : 'none';
  document.getElementById('pv-experience-container').innerHTML = expList.map((exp) => `
    <div class="mb-2">
      <div class="resume-row-head">
        <span class="resume-item-title">${escapeHtml(exp.role || '')}${exp.company ? ` &mdash; <span class="fw-normal text-secondary">${escapeHtml(exp.company)}</span>` : ''}</span>
        <span class="text-secondary small">${escapeHtml(exp.duration || '')}</span>
      </div>
      ${exp.location ? `<div class="resume-item-sub">${escapeHtml(exp.location)}</div>` : ''}
      ${exp.bullets && exp.bullets.length ? `<ul>${exp.bullets.map((b) => `<li>${escapeHtml(b)}</li>`).join('')}</ul>` : ''}
    </div>
  `).join('');

  // Projects
  const projList = (sections.projects || []).filter((p) => p.name || p.tools || p.link || (p.bullets && p.bullets.length));
  document.getElementById('pv-projects-block').style.display = projList.length ? 'block' : 'none';
  document.getElementById('pv-projects-container').innerHTML = projList.map((p) => `
    <div class="mb-2">
      <div class="resume-row-head">
        <span class="resume-item-title">${escapeHtml(p.name || '')}${p.tools ? ` <span class="fw-normal text-secondary small">| ${escapeHtml(p.tools)}</span>` : ''}</span>
        ${p.link ? `<span class="small text-muted">${escapeHtml(p.link)}</span>` : ''}
      </div>
      ${p.bullets && p.bullets.length ? `<ul>${p.bullets.map((b) => `<li>${escapeHtml(b)}</li>`).join('')}</ul>` : ''}
    </div>
  `).join('');

  // Certifications
  const certList = (sections.certifications || []).filter((c) => c.name || c.issuer || c.year);
  document.getElementById('pv-cert-block').style.display = certList.length ? 'block' : 'none';
  document.getElementById('pv-cert-container').innerHTML = certList.length
    ? `<ul>${certList.map((c) => `<li><strong>${escapeHtml(c.name || '')}</strong>${c.issuer ? ` &mdash; ${escapeHtml(c.issuer)}` : ''}${c.year ? ` (${escapeHtml(c.year)})` : ''}</li>`).join('')}</ul>`
    : '';

  const emptyGuide = document.getElementById('pv-empty-guide');
  if (emptyGuide) {
    const anySection = hasSummary || skillsList.length || eduList.length || expList.length || projList.length || certList.length;
    emptyGuide.classList.toggle('d-none', Boolean(anySection));
  }
}

// Persist Changes to Backend Database
async function saveResume(isSilent = false, downloadFormat = null) {
  if (isSaving) {
    pendingSave = true;
    return;
  }
  syncFormData();

  if (!resumeData.title) {
    setSaveStatus('error', 'Title required');
    if (!isSilent) toast('Resume title cannot be empty.', 'warning');
    return;
  }

  isSaving = true;
  setSaveStatus('saving', 'Saving...');

  const saveBtn = document.getElementById('btn-save-resume');
  const pdfBtn = document.getElementById('btn-save-pdf');
  const docxBtn = document.getElementById('btn-save-docx');
  const activeBtn = downloadFormat === 'pdf' ? pdfBtn : downloadFormat === 'docx' ? docxBtn : saveBtn;
  const originalHtml = activeBtn ? activeBtn.innerHTML : '';

  if (!isSilent && activeBtn) {
    activeBtn.disabled = true;
    activeBtn.innerHTML = `<span class="spinner-border spinner-border-sm me-1"></span> ${downloadFormat ? 'Preparing...' : 'Saving...'}`;
  }

  try {
    const res = await fetch(`/resume/${resumeId}/update`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'X-CSRFToken': getCsrfToken(),
      },
      body: JSON.stringify(resumeData),
    });

    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.status !== 'success') {
      throw new Error(data.message || `Save failed (HTTP ${res.status})`);
    }

    if (data.ats) {
      updateAtsPill(data.ats.total_score);
    }

    if (downloadFormat === 'pdf' && data.pdf_url) {
      setSaveStatus('saved', 'Saved & PDF exported');
      window.location.href = data.pdf_url;
    } else if (downloadFormat === 'docx' && data.docx_url) {
      setSaveStatus('saved', 'Saved & Word exported');
      window.location.href = data.docx_url;
    } else {
      setSaveStatus('saved', 'All changes saved');
      if (!isSilent) toast('Resume saved to database.', 'success');
    }
  } catch (err) {
    console.error('Save error:', err);
    setSaveStatus('error', 'Save failed');
    if (!isSilent) toast(err.message || 'Could not save changes.', 'danger');
  } finally {
    isSaving = false;
    if (!isSilent && activeBtn) {
      activeBtn.disabled = false;
      activeBtn.innerHTML = originalHtml;
    }
    if (pendingSave) {
      pendingSave = false;
      saveResume(true, null);
    }
  }
}

function updateAtsPill(score) {
  const pill = document.getElementById('ats-score-pill');
  if (!pill) return;
  pill.innerHTML = `<i class="bi bi-shield-check me-1"></i> ATS: ${score}/100`;
  pill.className = score >= 75
    ? 'badge bg-success bg-opacity-25 text-success border border-success border-opacity-25 py-2 px-3 rounded-pill fw-bold'
    : (score >= 50
      ? 'badge bg-warning bg-opacity-25 text-warning border border-warning border-opacity-25 py-2 px-3 rounded-pill fw-bold'
      : 'badge bg-danger bg-opacity-25 text-danger border border-danger border-opacity-25 py-2 px-3 rounded-pill fw-bold');
}

// Collect live skills string directly from form cards
function collectLiveSkillsString() {
  return gatherSkills()
    .map((s) => s.items)
    .filter((v) => v && v.trim())
    .join(', ');
}

// AI Summary
async function generateAiSummary() {
  const btn = document.getElementById('btn-ai-summary');
  const originalHtml = btn.innerHTML;
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Polishing...';

  try {
    const res = await fetch(`/api/resume/${resumeId}/ai/summary`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': getCsrfToken(),
      },
      body: JSON.stringify({
        role: document.getElementById('target-role-input').value,
        name: document.getElementById('full-name-input').value,
        summary: document.getElementById('summary-input').value,
        skills: collectLiveSkillsString(),
      }),
    });

    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.status !== 'success') {
      toast(data.message || 'Could not generate suggestion.', 'warning');
      return;
    }

    showAiSuggestionModal(
      'Professional Summary Suggestion',
      data.suggestion_id,
      data.suggestion,
      data.source,
      data.rationale,
      (acceptedText) => {
        document.getElementById('summary-input').value = acceptedText;
        syncFormData();
        renderPreview();
        updateSummaryCounter();
        triggerAutoSave();
      },
    );
  } catch (e) {
    console.error('AI summary error:', e);
    toast('Failed to reach the suggestion service.', 'danger');
  } finally {
    btn.disabled = false;
    btn.innerHTML = originalHtml;
  }
}

// AI Bullet Improvement
async function improveBullet(buttonElement) {
  const inputEl = buttonElement.closest('.bullet-row').querySelector('.bullet-input');
  const originalText = inputEl.value.trim();
  if (!originalText) {
    toast('Type a bullet point first before polishing.', 'warning');
    return;
  }

  const originalHtml = buttonElement.innerHTML;
  buttonElement.disabled = true;
  buttonElement.innerHTML = '<span class="spinner-border spinner-border-sm"></span>';

  try {
    const res = await fetch(`/api/resume/${resumeId}/ai/bullet`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': getCsrfToken(),
      },
      body: JSON.stringify({ text: originalText }),
    });

    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.status !== 'success') {
      toast(data.message || 'Could not polish bullet point.', 'warning');
      return;
    }

    showAiSuggestionModal(
      'Bullet Point Polish',
      data.suggestion_id,
      data.suggestion,
      data.source,
      data.rationale,
      (acceptedText) => {
        inputEl.value = acceptedText;
        syncFormData();
        renderPreview();
        triggerAutoSave();
      },
    );
  } catch (err) {
    console.error('AI bullet error:', err);
    toast('Failed to reach the suggestion service.', 'danger');
  } finally {
    buttonElement.disabled = false;
    buttonElement.innerHTML = originalHtml;
  }
}

async function updateSuggestionStatus(suggestionId, status) {
  if (!suggestionId) return;
  try {
    await fetch(`/api/resume/${resumeId}/ai/suggestion/${suggestionId}/status`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': getCsrfToken(),
      },
      body: JSON.stringify({ status }),
    });
  } catch (e) {
    // Non-blocking audit trail update
  }
}

function showAiSuggestionModal(title, suggestionId, suggestion, source, rationale, onAccept) {
  document.getElementById('ai-modal-title').innerHTML = `<i class="bi bi-stars text-primary"></i> ${escapeHtml(title)}`;
  document.getElementById('ai-modal-source').textContent = `Source: ${source}`;
  document.getElementById('ai-modal-rationale').textContent = rationale || '';
  const textarea = document.getElementById('ai-modal-suggestion-text');
  textarea.value = suggestion;

  const acceptBtn = document.getElementById('ai-modal-accept-btn');
  const newAcceptBtn = acceptBtn.cloneNode(true);
  acceptBtn.parentNode.replaceChild(newAcceptBtn, acceptBtn);

  const rejectBtn = document.getElementById('ai-modal-reject-btn');
  const newRejectBtn = rejectBtn.cloneNode(true);
  rejectBtn.parentNode.replaceChild(newRejectBtn, rejectBtn);

  newAcceptBtn.addEventListener('click', () => {
    onAccept(textarea.value);
    updateSuggestionStatus(suggestionId, 'accepted');
    const modal = bootstrap.Modal.getInstance(document.getElementById('aiSuggestionModal'));
    if (modal) modal.hide();
  });

  newRejectBtn.addEventListener('click', () => {
    updateSuggestionStatus(suggestionId, 'rejected');
  });

  const modalInstance = new bootstrap.Modal(document.getElementById('aiSuggestionModal'));
  modalInstance.show();
}

async function toggleAiHistory() {
  const panel = document.getElementById('ai-history-panel');
  if (!panel) return;
  if (!panel.classList.contains('d-none')) {
    panel.classList.add('d-none');
    return;
  }
  panel.classList.remove('d-none');
  panel.innerHTML = '<div class="small text-muted">Loading suggestion history...</div>';
  try {
    const res = await fetch(`/api/resume/${resumeId}/ai/history`);
    const data = await res.json();
    const list = data.history || [];
    if (!list.length) {
      panel.innerHTML = '<div class="small text-muted">No AI suggestions generated for this resume yet.</div>';
      return;
    }
    panel.innerHTML = list.map((item) => `
      <div class="p-2 mb-2 rounded-3 border bg-light small">
        <div class="d-flex justify-content-between align-items-center mb-1">
          <span class="badge bg-secondary-subtle text-dark">${escapeHtml(item.section_type)}</span>
          <span class="badge ${item.status === 'accepted' ? 'bg-success-subtle text-success' : item.status === 'rejected' ? 'bg-danger-subtle text-danger' : 'bg-warning-subtle text-warning'}">${escapeHtml(item.status)}</span>
        </div>
        <div class="text-dark">${escapeHtml(item.suggestion_text)}</div>
        <div class="text-muted mt-1" style="font-size:0.72rem;">${escapeHtml(item.created_at)}</div>
      </div>
    `).join('');
  } catch (e) {
    panel.innerHTML = '<div class="small text-danger">Failed to load history.</div>';
  }
}

// Dynamic Card Creators (fresh empty inputs only)
function addEducationItem() {
  const container = document.getElementById('education-items-list');
  const div = document.createElement('div');
  div.className = 'card p-3 mb-3 border rounded-3 education-item-card bg-white shadow-sm';
  div.innerHTML = `
    <div class="d-flex justify-content-between align-items-center mb-2">
      <span class="fw-semibold small text-primary"><i class="bi bi-book me-1"></i> Academic Entry</span>
      <button type="button" class="btn btn-link text-danger p-0" onclick="removeItemCard(this)" title="Remove education">
        <i class="bi bi-trash"></i>
      </button>
    </div>
    <div class="row g-2">
      <div class="col-12">
        <input type="text" class="form-control form-control-sm edu-degree" placeholder="Degree / Program" maxlength="180">
      </div>
      <div class="col-12">
        <input type="text" class="form-control form-control-sm edu-inst" placeholder="University / Institute" maxlength="200">
      </div>
      <div class="col-md-6">
        <input type="text" class="form-control form-control-sm edu-years" placeholder="Years (e.g. 2022 – 2026)" maxlength="60">
      </div>
      <div class="col-md-6">
        <input type="text" class="form-control form-control-sm edu-grade" placeholder="CGPA / Percentage" maxlength="60">
      </div>
      <div class="col-12">
        <input type="text" class="form-control form-control-sm edu-details" placeholder="Relevant Coursework / Honors (optional)" maxlength="600">
      </div>
    </div>
  `;
  container.appendChild(div);
  updateEmptyStates();
  div.querySelector('.edu-degree').focus();
}

function addSkillItem() {
  const container = document.getElementById('skills-items-list');
  const div = document.createElement('div');
  div.className = 'card p-3 mb-2 border rounded-3 skills-item-card bg-white shadow-sm';
  div.innerHTML = `
    <div class="d-flex justify-content-between align-items-center mb-2">
      <span class="fw-semibold small text-primary"><i class="bi bi-tag me-1"></i> Skill Category</span>
      <button type="button" class="btn btn-link text-danger p-0" onclick="removeItemCard(this)" title="Remove category">
        <i class="bi bi-trash"></i>
      </button>
    </div>
    <div class="row g-2">
      <div class="col-12">
        <label class="small text-muted mb-1">Category Name</label>
        <input type="text" class="form-control form-control-sm skill-cat" placeholder="e.g. Programming Languages" maxlength="100">
      </div>
      <div class="col-12">
        <label class="small text-muted mb-1">Skills (comma separated)</label>
        <textarea class="form-control form-control-sm skill-items" rows="2" placeholder="e.g. Python, SQL, Flask, Git" maxlength="600"></textarea>
      </div>
    </div>
  `;
  container.appendChild(div);
  updateEmptyStates();
  div.querySelector('.skill-cat').focus();
}

function addExperienceItem() {
  const container = document.getElementById('experience-items-list');
  const div = document.createElement('div');
  div.className = 'card p-3 mb-3 border rounded-3 experience-item-card bg-white shadow-sm';
  div.innerHTML = `
    <div class="d-flex justify-content-between align-items-center mb-2">
      <span class="fw-semibold small text-primary"><i class="bi bi-building me-1"></i> Role Details</span>
      <button type="button" class="btn btn-link text-danger p-0" onclick="removeItemCard(this)" title="Remove role">
        <i class="bi bi-trash"></i>
      </button>
    </div>
    <div class="row g-2 mb-2">
      <div class="col-md-6">
        <input type="text" class="form-control form-control-sm exp-role" placeholder="Role / Position" maxlength="150">
      </div>
      <div class="col-md-6">
        <input type="text" class="form-control form-control-sm exp-company" placeholder="Company Name" maxlength="150">
      </div>
      <div class="col-md-6">
        <input type="text" class="form-control form-control-sm exp-duration" placeholder="Duration (e.g. Jun 2025 – Aug 2025)" maxlength="80">
      </div>
      <div class="col-md-6">
        <input type="text" class="form-control form-control-sm exp-location" placeholder="Location / Remote" maxlength="120">
      </div>
    </div>
    <div class="bullets-wrapper">
      <div class="d-flex justify-content-between align-items-center mb-1">
        <label class="small fw-semibold text-secondary mb-0">Impact Bullets:</label>
        <button type="button" class="btn btn-link btn-sm p-0 text-decoration-none" onclick="addBulletRow(this, 'exp-bullet')">+ Add Bullet</button>
      </div>
      <div class="bullet-row input-group input-group-sm mb-1">
        <input type="text" class="form-control bullet-input exp-bullet" placeholder="Describe what you built or achieved..." maxlength="500">
        <button type="button" class="btn btn-outline-primary" onclick="improveBullet(this)" title="AI Polish"><i class="bi bi-stars"></i></button>
        <button type="button" class="btn btn-outline-secondary" onclick="removeBulletRow(this)" title="Remove bullet"><i class="bi bi-x"></i></button>
      </div>
    </div>
  `;
  container.appendChild(div);
  updateEmptyStates();
  div.querySelector('.exp-role').focus();
}

function addProjectItem() {
  const container = document.getElementById('project-items-list');
  const div = document.createElement('div');
  div.className = 'card p-3 mb-3 border rounded-3 project-item-card bg-white shadow-sm';
  div.innerHTML = `
    <div class="d-flex justify-content-between align-items-center mb-2">
      <span class="fw-semibold small text-primary"><i class="bi bi-terminal me-1"></i> Project Entry</span>
      <button type="button" class="btn btn-link text-danger p-0" onclick="removeItemCard(this)" title="Remove project">
        <i class="bi bi-trash"></i>
      </button>
    </div>
    <div class="row g-2 mb-2">
      <div class="col-12">
        <input type="text" class="form-control form-control-sm proj-name" placeholder="Project Title" maxlength="180">
      </div>
      <div class="col-md-6">
        <input type="text" class="form-control form-control-sm proj-tools" placeholder="Tools / Tech Stack" maxlength="250">
      </div>
      <div class="col-md-6">
        <input type="url" class="form-control form-control-sm proj-link" placeholder="https://github.com/..." maxlength="255">
      </div>
    </div>
    <div class="bullets-wrapper">
      <div class="d-flex justify-content-between align-items-center mb-1">
        <label class="small fw-semibold text-secondary mb-0">Accomplishments:</label>
        <button type="button" class="btn btn-link btn-sm p-0 text-decoration-none" onclick="addBulletRow(this, 'proj-bullet')">+ Add Bullet</button>
      </div>
      <div class="bullet-row input-group input-group-sm mb-1">
        <input type="text" class="form-control bullet-input proj-bullet" placeholder="Describe the technical outcome..." maxlength="500">
        <button type="button" class="btn btn-outline-primary" onclick="improveBullet(this)" title="AI Polish"><i class="bi bi-stars"></i></button>
        <button type="button" class="btn btn-outline-secondary" onclick="removeBulletRow(this)" title="Remove bullet"><i class="bi bi-x"></i></button>
      </div>
    </div>
  `;
  container.appendChild(div);
  updateEmptyStates();
  div.querySelector('.proj-name').focus();
}

function addCertificationItem() {
  const container = document.getElementById('cert-items-list');
  const div = document.createElement('div');
  div.className = 'card p-3 mb-2 border rounded-3 cert-item-card bg-white shadow-sm';
  div.innerHTML = `
    <div class="d-flex justify-content-between align-items-center mb-2">
      <span class="fw-semibold small text-primary"><i class="bi bi-shield-check me-1"></i> Certification</span>
      <button type="button" class="btn btn-link text-danger p-0" onclick="removeItemCard(this)" title="Remove certification">
        <i class="bi bi-trash"></i>
      </button>
    </div>
    <div class="row g-2">
      <div class="col-12">
        <input type="text" class="form-control form-control-sm cert-name" placeholder="Certification / Award Name" maxlength="200">
      </div>
      <div class="col-md-8">
        <input type="text" class="form-control form-control-sm cert-issuer" placeholder="Issuer / Organization" maxlength="180">
      </div>
      <div class="col-md-4">
        <input type="text" class="form-control form-control-sm cert-year" placeholder="Year" maxlength="30">
      </div>
    </div>
  `;
  container.appendChild(div);
  updateEmptyStates();
  div.querySelector('.cert-name').focus();
}

function addBulletRow(btn, bulletClass) {
  const wrapper = btn.closest('.bullets-wrapper');
  const div = document.createElement('div');
  div.className = 'bullet-row input-group input-group-sm mb-1';
  div.innerHTML = `
    <input type="text" class="form-control bullet-input ${bulletClass}" placeholder="Describe specific feature or metric achieved..." maxlength="500">
    <button type="button" class="btn btn-outline-primary" onclick="improveBullet(this)" title="AI Polish"><i class="bi bi-stars"></i></button>
    <button type="button" class="btn btn-outline-secondary" onclick="removeBulletRow(this)" title="Remove bullet"><i class="bi bi-x"></i></button>
  `;
  wrapper.appendChild(div);
  div.querySelector('input').focus();
}

function removeBulletRow(btn) {
  btn.closest('.bullet-row').remove();
  syncFormData();
  renderPreview();
  triggerAutoSave();
}

function removeItemCard(btn) {
  btn.closest('.card').remove();
  updateEmptyStates();
  syncFormData();
  renderPreview();
  triggerAutoSave();
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}
