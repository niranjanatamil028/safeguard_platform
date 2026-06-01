/* static/js/resume_builder.js — Resume Builder UI Logic */

// ── State ──
let skills = [];
let expCount  = 0;
let eduCount  = 0;
let certCount = 0;
let projCount = 0;

// ──────────────────────────────────────
//  SKILL TAG INPUT
// ──────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const skillInput = document.getElementById('skillInput');
  if (!skillInput) return;

  skillInput.addEventListener('keydown', e => {
    if (e.key === 'Enter' || e.key === ',') {
      e.preventDefault();
      const val = skillInput.value.replace(',', '').trim();
      if (val && !skills.includes(val)) {
        skills.push(val);
        renderTags();
      }
      skillInput.value = '';
    }
    if (e.key === 'Backspace' && skillInput.value === '' && skills.length > 0) {
      skills.pop();
      renderTags();
    }
  });

  // Start with one experience and education block
  addExperience();
  addEducation();
});

function renderTags() {
  const container = document.getElementById('skillTags');
  container.innerHTML = '';
  skills.forEach((skill, i) => {
    const span = document.createElement('span');
    span.className = 'tag';
    span.innerHTML = `${skill} <span class="tag-remove" onclick="removeSkill(${i})">✕</span>`;
    container.appendChild(span);
  });
}

function removeSkill(index) {
  skills.splice(index, 1);
  renderTags();
}

// ──────────────────────────────────────
//  EXPERIENCE BLOCKS
// ──────────────────────────────────────
function addExperience() {
  expCount++;
  const id = `exp_${expCount}`;
  const container = document.getElementById('experienceContainer');
  const div = document.createElement('div');
  div.className = 'entry-block';
  div.id = id;
  div.innerHTML = `
    <div class="entry-header">
      <span class="entry-title">Position ${expCount}</span>
      <button class="remove-btn" onclick="removeBlock('${id}')">✕</button>
    </div>
    <div class="form-grid">
      <div class="form-group">
        <label>Job Title *</label>
        <input type="text" id="${id}_title" placeholder="Software Engineer"/>
      </div>
      <div class="form-group">
        <label>Company *</label>
        <input type="text" id="${id}_company" placeholder="Acme Corp"/>
      </div>
      <div class="form-group">
        <label>Dates *</label>
        <input type="text" id="${id}_dates" placeholder="Jan 2022 – Present"/>
      </div>
      <div class="form-group">
        <label>Location</label>
        <input type="text" id="${id}_location" placeholder="Chennai, India"/>
      </div>
      <div class="form-group full-width">
        <label>Responsibilities (one per line) *</label>
        <textarea id="${id}_resp" rows="4"
          placeholder="Built REST APIs using Flask and deployed on AWS.&#10;Reduced page load time by 40% through caching strategies."></textarea>
      </div>
    </div>
  `;
  container.appendChild(div);
}

// ──────────────────────────────────────
//  EDUCATION BLOCKS
// ──────────────────────────────────────
function addEducation() {
  eduCount++;
  const id = `edu_${eduCount}`;
  const container = document.getElementById('educationContainer');
  const div = document.createElement('div');
  div.className = 'entry-block';
  div.id = id;
  div.innerHTML = `
    <div class="entry-header">
      <span class="entry-title">Degree ${eduCount}</span>
      <button class="remove-btn" onclick="removeBlock('${id}')">✕</button>
    </div>
    <div class="form-grid">
      <div class="form-group full-width">
        <label>Degree / Qualification *</label>
        <input type="text" id="${id}_degree" placeholder="B.E. Computer Science"/>
      </div>
      <div class="form-group full-width">
        <label>Institution *</label>
        <input type="text" id="${id}_institution" placeholder="Anna University, Chennai"/>
      </div>
      <div class="form-group">
        <label>Year of Graduation</label>
        <input type="text" id="${id}_year" placeholder="2022"/>
      </div>
      <div class="form-group">
        <label>GPA / Percentage</label>
        <input type="text" id="${id}_gpa" placeholder="8.5 / 10"/>
      </div>
    </div>
  `;
  container.appendChild(div);
}

// ──────────────────────────────────────
//  CERTIFICATION BLOCKS
// ──────────────────────────────────────
function addCert() {
  certCount++;
  const id = `cert_${certCount}`;
  const container = document.getElementById('certContainer');
  const div = document.createElement('div');
  div.className = 'entry-block';
  div.id = id;
  div.innerHTML = `
    <div class="entry-header">
      <span class="entry-title">Certification ${certCount}</span>
      <button class="remove-btn" onclick="removeBlock('${id}')">✕</button>
    </div>
    <div class="form-grid">
      <div class="form-group full-width">
        <label>Certification Name</label>
        <input type="text" id="${id}_name" placeholder="AWS Solutions Architect Associate"/>
      </div>
      <div class="form-group">
        <label>Issuing Body</label>
        <input type="text" id="${id}_issuer" placeholder="Amazon Web Services"/>
      </div>
      <div class="form-group">
        <label>Year</label>
        <input type="text" id="${id}_year" placeholder="2023"/>
      </div>
    </div>
  `;
  container.appendChild(div);
}

// ──────────────────────────────────────
//  PROJECT BLOCKS
// ──────────────────────────────────────
function addProject() {
  projCount++;
  const id = `proj_${projCount}`;
  const container = document.getElementById('projectContainer');
  const div = document.createElement('div');
  div.className = 'entry-block';
  div.id = id;
  div.innerHTML = `
    <div class="entry-header">
      <span class="entry-title">Project ${projCount}</span>
      <button class="remove-btn" onclick="removeBlock('${id}')">✕</button>
    </div>
    <div class="form-grid">
      <div class="form-group full-width">
        <label>Project Name</label>
        <input type="text" id="${id}_name" placeholder="E-Commerce Platform"/>
      </div>
      <div class="form-group full-width">
        <label>Description</label>
        <textarea id="${id}_desc" rows="2" placeholder="Built a full-stack e-commerce app with cart, payments, and admin dashboard."></textarea>
      </div>
      <div class="form-group full-width">
        <label>Technologies Used</label>
        <input type="text" id="${id}_tech" placeholder="React, Node.js, PostgreSQL, Stripe API"/>
      </div>
    </div>
  `;
  container.appendChild(div);
}

function removeBlock(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

// ──────────────────────────────────────
//  COLLECT FORM DATA
// ──────────────────────────────────────
function collectFormData() {
  // Helper to get trimmed value
  const v = id => (document.getElementById(id)?.value || '').trim();

  // Experience
  const experience = [];
  document.querySelectorAll('[id^="exp_"]').forEach(block => {
    const id = block.id;
    if (!id.includes('_title') && !id.includes('_company')) { // only root blocks
      const title   = v(`${id}_title`);
      const company = v(`${id}_company`);
      if (title || company) {
        experience.push({
          title,
          company,
          dates:           v(`${id}_dates`),
          location:        v(`${id}_location`),
          responsibilities: v(`${id}_resp`).split('\n').filter(l => l.trim()),
        });
      }
    }
  });

  // Education
  const education = [];
  document.querySelectorAll('[id^="edu_"]').forEach(block => {
    const id = block.id;
    if (!id.includes('_degree') && !id.includes('_institution')) {
      const degree = v(`${id}_degree`);
      if (degree) {
        education.push({
          degree,
          institution: v(`${id}_institution`),
          year:        v(`${id}_year`),
          gpa:         v(`${id}_gpa`),
        });
      }
    }
  });

  // Certifications
  const certifications = [];
  document.querySelectorAll('[id^="cert_"]').forEach(block => {
    const id = block.id;
    if (!id.includes('_name') && !id.includes('_issuer')) {
      const name = v(`${id}_name`);
      if (name) {
        certifications.push({ name, issuer: v(`${id}_issuer`), year: v(`${id}_year`) });
      }
    }
  });

  // Projects
  const projects = [];
  document.querySelectorAll('[id^="proj_"]').forEach(block => {
    const id = block.id;
    if (!id.includes('_name') && !id.includes('_desc') && !id.includes('_tech')) {
      const name = v(`${id}_name`);
      if (name) {
        projects.push({ name, description: v(`${id}_desc`), tech: v(`${id}_tech`) });
      }
    }
  });

  return {
    name:            v('name'),
    email:           v('email'),
    phone:           v('phone'),
    location:        v('location'),
    linkedin:        v('linkedin'),
    summary:         v('summary'),
    skills,
    experience,
    education,
    certifications,
    projects,
  };
}

// ──────────────────────────────────────
//  SUBMIT — BUILD RESUME
// ──────────────────────────────────────
async function buildResume() {
  const data = collectFormData();

  // Basic validation
  if (!data.name)  { alert('Please enter your full name.');  return; }
  if (!data.email) { alert('Please enter your email.');       return; }
  if (!data.phone) { alert('Please enter your phone number.'); return; }
  if (data.skills.length === 0) { alert('Please add at least one skill.'); return; }
  if (data.experience.length === 0) { alert('Please add at least one work experience.'); return; }
  if (data.education.length === 0)  { alert('Please add at least one education entry.'); return; }

  document.getElementById('loader').style.display = 'block';

  try {
    const response = await fetch('/api/build-resume', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });

    if (!response.ok) {
      const err = await response.json();
      alert(err.error || 'Failed to build resume.');
      return;
    }

    // Trigger PDF download
    const blob = await response.blob();
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement('a');
    a.href     = url;
    a.download = 'ATS_Resume.pdf';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

  } catch (err) {
    alert('Server error. Please try again.');
    console.error(err);
  } finally {
    document.getElementById('loader').style.display = 'none';
  }
}
