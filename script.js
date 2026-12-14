const API = "";  // same origin (Flask serves the frontend). Use "http://127.0.0.1:5000" if opening index.html directly.
const $ = (id) => document.getElementById(id);

const form = $("form");
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const err = $("error"); err.hidden = true;
  const payload = Object.fromEntries(new FormData(form).entries());
  $("submit").disabled = true;
  try {
    const res = await fetch(`${API}/api/predict`, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Something went wrong.");
    showResult(data);
    loadHistory();
  } catch (ex) {
    err.textContent = ex.message; err.hidden = false;
  } finally {
    $("submit").disabled = false;
  }
});

function showResult(d) {
  $("empty").hidden = true; $("out").hidden = false;
  $("score").textContent = d.predicted_score;
  $("fill").style.width = d.predicted_score + "%";
  $("grade").textContent = "Grade " + d.grade;
  const r = $("risk"); r.textContent = d.risk + " risk"; r.className = "chip risk-" + d.risk;
  $("tips").innerHTML = "";
  d.suggestions.forEach((t) => { const li = document.createElement("li"); li.textContent = t; $("tips").appendChild(li); });
}

async function loadHistory() {
  const [rows, st] = await Promise.all([
    fetch(`${API}/api/predictions`).then((r) => r.json()),
    fetch(`${API}/api/stats`).then((r) => r.json()),
  ]);
  $("stats").textContent = `${st.total} saved · average ${st.average} · ${st.high_risk} high risk`;
  $("none").hidden = rows.length > 0;
  const body = $("rows"); body.innerHTML = "";
  rows.forEach((r) => {
    const tr = document.createElement("tr");
    [r.name, r.roll_no, r.predicted_score, r.grade, r.risk, r.created_at].forEach((v, i) => {
      const td = document.createElement("td"); td.textContent = v;
      if (i === 4) td.className = "risk-" + v;
      tr.appendChild(td);
    });
    const td = document.createElement("td");
    const b = document.createElement("button"); b.textContent = "Delete";
    b.onclick = async () => { await fetch(`${API}/api/predictions/${r.id}`, { method: "DELETE" }); loadHistory(); };
    td.appendChild(b); tr.appendChild(td); body.appendChild(tr);
  });
}
loadHistory();
