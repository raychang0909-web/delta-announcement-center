const list = document.querySelector("#announcement-list");
const search = document.querySelector("#search");
const count = document.querySelector("#count");
const sourceNote = document.querySelector("#source-note");
let announcements = [];

function formatDate(value) {
  const [year, month, day] = value.split("-");
  return `${year}/${month}/${day}`;
}
function render() {
  const keyword = search.value.trim().toLocaleLowerCase("zh-TW");
  const filtered = announcements.filter(item =>
    `${item.title} ${item.summary}`.toLocaleLowerCase("zh-TW").includes(keyword)
  );
  count.textContent = `共 ${filtered.length} 則公告`;
  if (!filtered.length) {
    list.innerHTML = '<p class="state">找不到符合條件的公告。</p>';
    return;
  }
  list.innerHTML = filtered.map(item => `
    <article class="announcement">
      <time class="date" datetime="${item.date}">${formatDate(item.date)}</time>
      <div><h3>${escapeHTML(item.title)}</h3><p>${escapeHTML(item.summary)}</p></div>
    </article>`).join("");
}
function escapeHTML(value) {
  return String(value).replace(/[&<>"']/g, char => ({
    "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"
  })[char]);
}
search.addEventListener("input", render);
fetch("./announcements.json")
  .then(response => { if (!response.ok) throw new Error("公告資料讀取失敗"); return response.json(); })
  .then(data => {
    announcements = (data.announcements || []).slice().sort((a,b) => b.date.localeCompare(a.date));
    sourceNote.textContent = `資料來源：${data.source || "官方公告整理"}。資料整理日期：${data.updatedAt || "未提供"}。摘要以版本、模式、活動與修正資訊為主，詳細內容請以官方公告為準。`;
    render();
  })
  .catch(() => {
    list.innerHTML = '<p class="state">公告資料暫時無法載入，請稍後重新整理。</p>';
    count.textContent = "載入失敗";
  });