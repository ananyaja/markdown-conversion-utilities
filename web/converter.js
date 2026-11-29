function normalizeText(val) {
  return String(val ?? "").replace(/\s+/g, " ").trim();
}

function wrapWithBr(text, limit) {
  const cleaned = normalizeText(text);
  if (!cleaned) return "";
  const width = Math.max(1, Number(limit) || cleaned.length);
  const escaped = cleaned.replace(/\|/g, "\\|");
  if (cleaned.length <= width) return escaped;

  const words = cleaned.split(" ");
  const lines = [];
  let current = "";

  for (const word of words) {
    if (word.length > width) {
      if (current) {
        lines.push(current);
        current = "";
      }
      for (let i = 0; i < word.length; i += width) {
        lines.push(word.slice(i, i + width));
      }
      continue;
    }
    const candidate = current ? `${current} ${word}` : word;
    if (candidate.length <= width) {
      current = candidate;
    } else {
      lines.push(current);
      current = word;
    }
  }
  if (current) lines.push(current);
  return lines.map((line) => line.replace(/\|/g, "\\|")).join("<br>");
}

function parseCsvRows(csvText) {
  const rows = [];
  let row = [];
  let field = "";
  let inQuotes = false;

  for (let i = 0; i < csvText.length; i++) {
    const ch = csvText[i];
    const next = csvText[i + 1];

    if (inQuotes) {
      if (ch === '"' && next === '"') {
        field += '"';
        i++;
      } else if (ch === '"') {
        inQuotes = false;
      } else {
        field += ch;
      }
    } else {
      if (ch === '"') {
        inQuotes = true;
      } else if (ch === ",") {
        row.push(field);
        field = "";
      } else if (ch === "\n" || ch === "\r") {
        if (ch === "\r" && next === "\n") i++;
        row.push(field);
        if (row.some((cell) => cell.trim() !== "")) rows.push(row);
        row = [];
        field = "";
      } else {
        field += ch;
      }
    }
  }
  row.push(field);
  if (row.some((cell) => cell.trim() !== "")) rows.push(row);
  return rows;
}

function rowsToMarkdown(rows, customLimitsStr) {
  if (!rows.length) return { md: "", stats: "" };
  const numCols = Math.max(...rows.map((r) => r.length));
  const padded = rows.map((r) => {
    const cleaned = r.map(normalizeText);
    while (cleaned.length < numCols) cleaned.push("");
    return cleaned;
  });

  const maxLens = Array.from({ length: numCols }, (_, c) =>
    Math.max(...padded.map((r) => r[c].length), 0)
  );

  const parsedLimits = String(customLimitsStr || "")
    .split(",")
    .map((x) => parseInt(x.trim(), 10))
    .filter((n) => !Number.isNaN(n) && n > 0);

  const limits = maxLens.map((maxVal, idx) => parsedLimits[idx] ?? maxVal);

  const headerLine = "| " + padded[0].map((h, i) => wrapWithBr(h, limits[i])).join(" | ") + " |";
  const sepLine = "| " + Array(numCols).fill(":---").join(" | ") + " |";
  const bodyLines = padded
    .slice(1)
    .map((r) => "| " + r.map((cell, i) => wrapWithBr(cell, limits[i])).join(" | ") + " |");

  const stats = padded[0]
    .map((h, i) => `${h || "Col_" + (i + 1)}: max ${maxLens[i]} chars -> wrap ${limits[i]}`)
    .join(" | ");

  return {
    md: [headerLine, sepLine, ...bodyLines].join("\n"),
    stats,
  };
}

function splitTextToChunks(text, chunkSize) {
  const cleaned = normalizeText(text);
  if (!cleaned) return [];
  const size = Math.max(1, Number(chunkSize) || 80);
  const words = cleaned.split(" ");
  const chunks = [];
  let current = "";

  for (const word of words) {
    if (word.length > size) {
      if (current) {
        chunks.push(current);
        current = "";
      }
      for (let i = 0; i < word.length; i += size) {
        chunks.push(word.slice(i, i + size));
      }
      continue;
    }
    const candidate = current ? `${current} ${word}` : word;
    if (candidate.length <= size) {
      current = candidate;
    } else {
      chunks.push(current);
      current = word;
    }
  }
  if (current) chunks.push(current);
  return chunks;
}

function toCsvString(rows) {
  return rows
    .map((r) =>
      r
        .map((cell) => {
          const s = String(cell ?? "");
          return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
        })
        .join(",")
    )
    .join("\n");
}

function switchTab(tabId) {
  document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
  document.getElementById(tabId).classList.add("active");
}

function runTextConverter() {
  const raw = document.getElementById("textInput").value;
  const size = document.getElementById("chunkSizeInput").value;
  const limitsInput = document.getElementById("textLimitsInput").value;

  const chunks = splitTextToChunks(raw, size);
  const rows = [["chunk_id", "char_count", "text"]];
  chunks.forEach((c, idx) => rows.push([String(idx + 1), String(c.length), c]));

  const csvOut = toCsvString(rows);
  const { md, stats } = rowsToMarkdown(rows, limitsInput);

  document.getElementById("textStats").textContent = `Chunks: ${chunks.length} | ${stats}`;
  document.getElementById("textCsvOutput").textContent = csvOut;
  document.getElementById("textMdOutput").textContent = md;
}

function runCsvConverter() {
  const csvRaw = document.getElementById("csvInput").value;
  const limitsInput = document.getElementById("csvLimitsInput").value;
  const rows = parseCsvRows(csvRaw);
  const { md, stats } = rowsToMarkdown(rows, limitsInput);

  document.getElementById("csvStats").textContent = stats || "No rows detected.";
  document.getElementById("csvMdOutput").textContent = md;
}

async function copyOutput(elementId, statusId) {
  const el = document.getElementById(elementId);
  const statusEl = statusId ? document.getElementById(statusId) : null;
  const content = el ? el.textContent : "";

  if (!content.trim()) {
    if (statusEl) statusEl.textContent = "Nothing to copy yet.";
    return;
  }

  try {
    await navigator.clipboard.writeText(content);
    if (statusEl) statusEl.textContent = "Copied to clipboard.";
  } catch {
    const temp = document.createElement("textarea");
    temp.value = content;
    document.body.appendChild(temp);
    temp.select();
    document.execCommand("copy");
    document.body.removeChild(temp);
    if (statusEl) statusEl.textContent = "Copied to clipboard.";
  }
}

function downloadOutput(elementId, filename, mimeType, statusId) {
  const el = document.getElementById(elementId);
  const statusEl = statusId ? document.getElementById(statusId) : null;
  const content = el ? el.textContent : "";

  if (!content.trim()) {
    if (statusEl) statusEl.textContent = "Nothing to download yet.";
    return;
  }

  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);

  if (statusEl) statusEl.textContent = `Downloaded ${filename}.`;
}

function handleCsvFileUpload(event, statusId) {
  const file = event.target.files && event.target.files[0];
  const statusEl = statusId ? document.getElementById(statusId) : null;

  if (!file) {
    if (statusEl) statusEl.textContent = "No file selected.";
    return;
  }

  const reader = new FileReader();
  reader.onload = function (e) {
    const text = String(e.target.result || "");
    document.getElementById("csvInput").value = text;
    if (statusEl) {
      statusEl.textContent = `Loaded ${file.name} (${text.length} chars).`;
    }
    runCsvConverter();
  };
  reader.onerror = function () {
    if (statusEl) {
      statusEl.textContent = `Could not read ${file.name}.`;
    }
  };
  reader.readAsText(file, "UTF-8");
}

function clearTextTab() {
  document.getElementById("textInput").value = "";
  document.getElementById("chunkSizeInput").value = "80";
  document.getElementById("textLimitsInput").value = "";
  document.getElementById("textStats").textContent = "";
  document.getElementById("textCsvActionStatus").textContent = "";
  document.getElementById("textMdActionStatus").textContent = "";
  document.getElementById("textCsvOutput").textContent = "";
  document.getElementById("textMdOutput").textContent = "";
}

function clearCsvTab() {
  const fileInput = document.getElementById("csvFileInput");
  if (fileInput) fileInput.value = "";
  document.getElementById("csvInput").value = "";
  document.getElementById("csvLimitsInput").value = "";
  document.getElementById("csvUploadStatus").textContent = "";
  document.getElementById("csvStats").textContent = "";
  document.getElementById("csvMdActionStatus").textContent = "";
  document.getElementById("csvMdOutput").textContent = "";
}