// script.js
const API_BASE = "http://127.0.0.1:8000";

function setAuthMessage(msg) {
  document.getElementById("authMsg").innerText = msg;
}

function showUser() {
  const u = localStorage.getItem("username");
  if (u) {
    document.getElementById("userInfo").innerText = `Logged in as: ${u}`;
    document.getElementById("saveActions").style.display = "block";
  } else {
    document.getElementById("userInfo").innerText = "";
    document.getElementById("saveActions").style.display = "none";
  }
}

// --- SIGNUP ---
document.getElementById("signupBtn").addEventListener("click", async () => {
  const username = document.getElementById("username").value;
  const password = document.getElementById("password").value;
  if (!username || !password) { setAuthMessage("Enter username & password"); return; }

  try {
    const res = await fetch(`${API_BASE}/signup`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || data.message || "Signup failed");
    setAuthMessage("Signup success. Please login.");
  } catch (err) {
    setAuthMessage("Signup error: " + err.message);
  }
});

// --- LOGIN ---
document.getElementById("loginBtn").addEventListener("click", async () => {
  const username = document.getElementById("username").value;
  const password = document.getElementById("password").value;
  if (!username || !password) { setAuthMessage("Enter username & password"); return; }

  try {
    const res = await fetch(`${API_BASE}/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Login failed");

    localStorage.setItem("token", data.access_token);
    localStorage.setItem("username", username);
    setAuthMessage("Login successful");
    showUser();
  } catch (err) {
    setAuthMessage("Login error: " + err.message);
  }
});

showUser();

let lastAnalysis = null;

// --- RESUME UPLOAD & ANALYZE ---
document.getElementById("resumeForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fileInput = document.getElementById("resumeFile");
  const file = fileInput.files[0];
  if (!file) { alert("Please choose a file"); return; }

  const fd = new FormData();
  fd.append("file", file);

  try {
    const res = await fetch(`${API_BASE}/analyze_resume`, {
      method: "POST",
      body: fd
    });

    if (!res.ok) {
      const txt = await res.text();
      throw new Error(txt || res.status);
    }

    const data = await res.json();
    lastAnalysis = data;

    // populate template select
    const sel = document.getElementById("templateSelect");
    sel.innerHTML = data.available_templates.map(t => `<option value="${t}">${t}</option>`).join("");

    // show section-wise scoring
    const sc = data.section_scores || {};
    const output = document.getElementById("output");
    output.innerHTML = `
      <h3>Overall ATS Score: ${data.ats_score}</h3>
      <h4>Section Scores</h4>
      <ul>
        <li>Skills: ${sc.skills}</li>
        <li>Experience: ${sc.experience}</li>
        <li>Education: ${sc.education}</li>
        <li>Formatting: ${sc.formatting}</li>
      </ul>
      <h4>Suggestions:</h4>
      <ul>${data.suggestions.map(s => `<li>${s}</li>`).join('')}</ul>
      <h4>Improved Resume Preview:</h4>
      <pre id="improvedPreview">${data.improved_text}</pre>
      <div>
        <button id="downloadDocx">Download .docx</button>
      </div>
    `;

    // --- DOWNLOAD IMPROVED RESUME AS .DOCX ---
    document.getElementById("downloadDocx").addEventListener("click", async () => {
      try {
        const selTemplate = document.getElementById("templateSelect").value;
        const genRes = await fetch(`${API_BASE}/generate_docx`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            improved_text: data.improved_text,
            filename: "improved_resume.docx",
            template: selTemplate
          })
        });

        if (!genRes.ok) {
          const t = await genRes.text();
          throw new Error(t || genRes.status);
        }

        const blob = await genRes.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "improved_resume.docx";
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);
      } catch (err) {
        alert("Download failed: " + err.message);
      }
    });

  } catch (err) {
    alert("Analyze failed: " + err.message);
    console.error(err);
  }
});

// --- SAVE IMPROVED RESUME ---
document.getElementById("saveBtn").addEventListener("click", async () => {
  const token = localStorage.getItem("token");
  if (!token) { alert("Please login to save"); return; }
  if (!lastAnalysis) { alert("No analysis to save. Upload first."); return; }

  const templateVal = document.getElementById("templateSelect").value;
  try {
    const res = await fetch(`${API_BASE}/save_resume`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${token}`
      },
      body: JSON.stringify({
        improved_text: lastAnalysis.improved_text,
        filename: "saved_resume.docx",
        template: templateVal
      })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || data.message || "Save failed");
    alert("Saved resume (id: " + data.resume_id + ")");
  } catch (err) {
    alert("Save failed: " + err.message);
  }
});

// --- LIST & DOWNLOAD SAVED RESUMES ---
document.getElementById("listBtn").addEventListener("click", async () => {
  const token = localStorage.getItem("token");
  if (!token) { alert("Please login"); return; }

  try {
    const res = await fetch(`${API_BASE}/my_resumes`, {
      headers: { "Authorization": `Bearer ${token}` }
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to load");

    const listDiv = document.getElementById("savedList");
    if (!data.resumes.length) {
      listDiv.innerHTML = "<p>No saved resumes</p>";
      return;
    }

    listDiv.innerHTML = `<h4>Your Saved Resumes</h4>` + data.resumes.map(r => `
      <div>
        <b>${r.filename}</b> - ${new Date(r.created_at).toLocaleString()} - template: ${r.template || 'simple'}
        <button data-id="${r.id}" class="downloadSaved">Download</button>
      </div>
    `).join("");

    document.querySelectorAll(".downloadSaved").forEach(btn => {
      btn.addEventListener("click", async (e) => {
        const id = e.target.getAttribute("data-id");
        const dlRes = await fetch(`${API_BASE}/download_resume/${id}`, {
          headers: { "Authorization": `Bearer ${token}` }
        });

        if (!dlRes.ok) {
          const t = await dlRes.text();
          alert("Download failed: " + t);
          return;
        }

        const blob = await dlRes.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `saved_resume_${id}.docx`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);
      });
    });
  } catch (err) {
    alert("Error: " + err.message);
  }
});

// --- LOGOUT ---
function logout() {
  localStorage.removeItem("username");
  localStorage.removeItem("token");
  window.location.href = "login.html";
}






