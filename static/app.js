const $ = (id) => document.getElementById(id);

const btn = $("btn");
const copyAllBtn = $("copyAll");
const result = $("result");
const errorBox = $("error");

function renderIdeas(ideas){
  result.innerHTML = "";
  const allText = [];

  ideas.forEach((it) => {
    allText.push(
      `#${it.no} ${it.judul}\n` +
      `Target: ${it.target} | Goal: ${it.goal} | Tone: ${it.tone} | Format: ${it.format}\n\n` +
      `${it.script}\n\n` +
      `Hashtags: ${it.hashtags}\n` +
      `-------------------------\n`
    );

    const div = document.createElement("div");
    div.className = "idea";
    div.innerHTML = `
      <h3>${it.no}. ${it.judul}</h3>
      <div class="meta">
        <span class="badge">Target: ${it.target}</span>
        <span class="badge">Goal: ${it.goal}</span>
        <span class="badge">Tone: ${it.tone}</span>
        <span class="badge">Format: ${it.format}</span>
      </div>
      <pre>${it.script}</pre>
      <div class="hash">${it.hashtags}</div>
    `;
    result.appendChild(div);
  });

  return allText.join("\n");
}

btn.addEventListener("click", async () => {
  errorBox.textContent = "";
  result.innerHTML = "";
  copyAllBtn.disabled = true;

  const niche = $("niche").value.trim();
  const audience = $("audience").value.trim();
  const goal = $("goal").value.trim();
  const tone = $("tone").value.trim();
  const count = parseInt($("count").value || "20", 10);

  if(!niche){
    errorBox.textContent = "Niche wajib diisi.";
    return;
  }

  btn.disabled = true;
  btn.textContent = "Generating...";

  try{
    const res = await fetch("/api/generate", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({ niche, audience, goal, tone, count })
    });

    const data = await res.json();
    if(!res.ok){
      errorBox.textContent = data.error || "Terjadi error.";
      return;
    }

    const textAll = renderIdeas(data.ideas);

    copyAllBtn.disabled = false;
    copyAllBtn.onclick = async () => {
      await navigator.clipboard.writeText(textAll);
      copyAllBtn.textContent = "Copied!";
      setTimeout(() => copyAllBtn.textContent = "Copy Semua", 1200);
    };

  }catch(e){
    errorBox.textContent = "Gagal konek ke server. Coba refresh.";
  }finally{
    btn.disabled = false;
    btn.textContent = "Generate";
  }
});
