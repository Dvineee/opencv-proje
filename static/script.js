const resultsEl = document.getElementById('results');
const configEl = document.getElementById('config');
const areasEl = document.getElementById('areas');
const form = document.getElementById('area-form');
const pickBtn = document.getElementById('pick-area');
const modal = document.getElementById('screenshot-modal');
const modalCancel = document.getElementById('modal-cancel');
const canvas = document.getElementById('screenshot-canvas');
const ctx = canvas ? canvas.getContext('2d', { willReadFrequently: true }) : null;

let configData = null;

async function loadConfig() {
  const response = await fetch('/api/config');
  const data = await response.json();
  configData = data;
  configEl.textContent = JSON.stringify(data, null, 2);
  renderAreas(data.areas || []);
  return data;
}

function renderAreas(areas) {
  if (!areas.length) {
    areasEl.innerHTML = '<p>Henüz alan yok.</p>';
    return;
  }

  areasEl.innerHTML = areas.map((area) => `
    <div class="result-item">
      <strong>${area.name}</strong> (${area.enabled ? 'Aktif' : 'Pasif'})<br />
      ${area.left}, ${area.top}, ${area.width}, ${area.height}
    </div>
  `).join('');
}

function renderResults(results) {
  if (!results || !results.length) {
    resultsEl.innerHTML = '<p>Henüz alan verisi yok.</p>';
    return;
  }

  resultsEl.innerHTML = results.map((item) => `
    <div class="result-item">
      <strong>${item.name}</strong><br />
      Sayı: ${item.number ?? '—'}<br />
      Renk: ${item.color}<br />
      Güven: ${item.confidence}
    </div>
  `).join('');
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const payload = {
    name: document.getElementById('area-name').value,
    left: Number(document.getElementById('area-left').value),
    top: Number(document.getElementById('area-top').value),
    width: Number(document.getElementById('area-width').value),
    height: Number(document.getElementById('area-height').value),
  };
  const response = await fetch('/api/areas', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (response.ok) {
    await loadConfig();
  }
});

pickBtn.addEventListener('click', async () => {
  // Fetch screenshot and show modal for area selection
  const resp = await fetch('/api/screenshot');
  if (!resp.ok) {
    alert('Pencere bulunamadı veya ekran görüntüsü alınamıyor.');
    return;
  }
  const blob = await resp.blob();
  const img = new Image();
  img.onload = () => {
    // Original game resolution (1920x1040)
    const originalWidth = 1920;
    const originalHeight = 1040;
    
    // Scale canvas to fit viewport while maintaining aspect ratio
    const maxWidth = Math.min(window.innerWidth * 0.9, 1200);
    const maxHeight = Math.min(window.innerHeight * 0.85, 650);
    const displayScale = Math.min(maxWidth / originalWidth, maxHeight / originalHeight);
    
    canvas.width = originalWidth;
    canvas.height = originalHeight;
    
    // Draw scaled image to canvas (canvas handles display scaling)
    const scaledWidth = originalWidth * displayScale;
    const scaledHeight = originalHeight * displayScale;
    
    // Use CSS to scale the canvas for display
    canvas.style.width = scaledWidth + 'px';
    canvas.style.height = scaledHeight + 'px';
    
    ctx.drawImage(img, 0, 0, originalWidth, originalHeight);
    
    // Cache background image for redrawing
    backgroundImage = ctx.getImageData(0, 0, canvas.width, canvas.height);
    
    // Store the display scale (canvas CSS scale / canvas internal size)
    canvasScale = displayScale;
    
    modal.style.display = 'block';
  };
  img.src = URL.createObjectURL(blob);
});

modalCancel.addEventListener('click', () => {
  modal.style.display = 'none';
});

let dragStart = null;
let dragEnd = null;
let canvasScale = 1;
let backgroundImage = null;

canvas.addEventListener('mousedown', (e) => {
  const rect = canvas.getBoundingClientRect();
  // Convert screen coordinates to canvas internal coordinates (1920x1040)
  const x = (e.clientX - rect.left) * (canvas.width / rect.width);
  const y = (e.clientY - rect.top) * (canvas.height / rect.height);
  dragStart = { x: Math.max(0, Math.min(x, canvas.width)), y: Math.max(0, Math.min(y, canvas.height)) };
});

canvas.addEventListener('mousemove', (e) => {
  if (!dragStart) return;
  const rect = canvas.getBoundingClientRect();
  // Convert screen coordinates to canvas internal coordinates
  const x = (e.clientX - rect.left) * (canvas.width / rect.width);
  const y = (e.clientY - rect.top) * (canvas.height / rect.height);
  dragEnd = { x: Math.max(0, Math.min(x, canvas.width)), y: Math.max(0, Math.min(y, canvas.height)) };
  
  // Redraw background image
  if (backgroundImage) {
    ctx.putImageData(backgroundImage, 0, 0);
  }
  
  // Draw rectangle
  const rectX = Math.min(dragStart.x, dragEnd.x);
  const rectY = Math.min(dragStart.y, dragEnd.y);
  const rectW = Math.abs(dragEnd.x - dragStart.x);
  const rectH = Math.abs(dragEnd.y - dragStart.y);
  
  ctx.strokeStyle = '#00FF00';
  ctx.lineWidth = 3;
  ctx.strokeRect(rectX, rectY, rectW, rectH);
});

canvas.addEventListener('mouseup', (e) => {
  if (!dragStart) return;
  const rect = canvas.getBoundingClientRect();
  // Convert screen coordinates to canvas internal coordinates
  const x = (e.clientX - rect.left) * (canvas.width / rect.width);
  const y = (e.clientY - rect.top) * (canvas.height / rect.height);
  dragEnd = { x: Math.max(0, Math.min(x, canvas.width)), y: Math.max(0, Math.min(y, canvas.height)) };
  
  // Get rectangle coordinates in original game resolution
  const finalX = Math.round(Math.min(dragStart.x, dragEnd.x));
  const finalY = Math.round(Math.min(dragStart.y, dragEnd.y));
  const finalW = Math.round(Math.abs(dragEnd.x - dragStart.x));
  const finalH = Math.round(Math.abs(dragEnd.y - dragStart.y));
  
  // Fill form fields with selected values
  document.getElementById('area-left').value = finalX;
  document.getElementById('area-top').value = finalY;
  document.getElementById('area-width').value = finalW;
  document.getElementById('area-height').value = finalH;
  
  modal.style.display = 'none';
  dragStart = null;
  dragEnd = null;
});

async function start() {
  await loadConfig();
  try {
    const ws = new WebSocket(`ws://${window.location.host}/ws`);
    ws.onopen = () => {
      console.log('WebSocket connected');
    };
    ws.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data);
        if (payload.type === 'update') {
          renderResults(payload.results);
        }
      } catch (e) {
        console.error('Error parsing WebSocket message:', e);
      }
    };
    ws.onerror = (err) => {
      console.error('WebSocket error:', err);
    };
    ws.onclose = () => {
      console.log('WebSocket closed');
    };
  } catch (e) {
    console.error('Failed to connect WebSocket:', e);
  }
}

start();
