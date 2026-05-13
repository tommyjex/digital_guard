const tableBody = document.getElementById("issuesTableBody");
const devicesTableBody = document.getElementById("devicesTableBody");
const deviceKeywordInput = document.getElementById("deviceKeyword");
const deviceSearchBtn = document.getElementById("deviceSearchBtn");
const keywordInput = document.getElementById("keyword");
const statusFilter = document.getElementById("statusFilter");
const searchBtn = document.getElementById("searchBtn");
const refreshBtn = document.getElementById("refreshBtn");

async function requestJson(url, options = {}) {
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.message || "请求失败");
  }
  return data;
}

function renderRows(items) {
  tableBody.innerHTML = "";
  items.forEach((item) => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${item["问题单编号"]}</td>
      <td>${item["问题标题"]}</td>
      <td>${item["关联设备"]}</td>
      <td>${item["当前状态"]}</td>
      <td>${item["汇报联系人"]}</td>
      <td>${item["抄送联系人"]}</td>
      <td>${item["最近发现时间"]}</td>
      <td>${item["通知次数"]}</td>
      <td>${item["复核结果"]}</td>
    `;
    tableBody.appendChild(row);
  });
}

function renderDeviceRows(items) {
  devicesTableBody.innerHTML = "";
  items.forEach((item) => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${item["设备id"]}</td>
      <td>${item["设备序列号"]}</td>
      <td>${item["设备名称"]}</td>
      <td>${item["通道号"]}</td>
      <td>${item["状态"]}</td>
      <td>${item["创建时间"]}</td>
    `;
    devicesTableBody.appendChild(row);
  });
}

async function loadIssues() {
  const params = new URLSearchParams();
  if (keywordInput.value.trim()) params.set("keyword", keywordInput.value.trim());
  if (statusFilter.value) params.set("status", statusFilter.value);
  const data = await requestJson(`/api/issues?${params.toString()}`);
  renderRows(data);
}

async function loadDevices() {
  const params = new URLSearchParams();
  if (deviceKeywordInput.value.trim()) {
    params.set("keyword", deviceKeywordInput.value.trim());
  }
  const data = await requestJson(`/api/devices?${params.toString()}`);
  renderDeviceRows(data);
}

searchBtn.addEventListener("click", loadIssues);
refreshBtn.addEventListener("click", loadIssues);
deviceSearchBtn.addEventListener("click", loadDevices);

loadIssues().catch((error) => alert(error.message));
loadDevices().catch((error) => alert(error.message));
