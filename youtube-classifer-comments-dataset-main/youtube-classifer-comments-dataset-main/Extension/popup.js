document.getElementById("fetchBtn").addEventListener("click", async () => {
  let [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  let videoId = new URLSearchParams(new URL(tab.url).search).get("v");
  let selected = document.getElementById("categorySelect").value;

  if (!videoId) {
    document.getElementById("result").innerText = "No video detected!";
    return;
  }

  const res = await fetch("http://127.0.0.1:8000/classify_comments", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ video_id: videoId }),
  });

  const data = await res.json();
  const comments = data[selected] || [];
  let output = `<h4>${selected} Comments (${comments.length})</h4>`;
  output += comments.map(c => `<p>• ${c}</p>`).join("");
  document.getElementById("result").innerHTML = output;
});
