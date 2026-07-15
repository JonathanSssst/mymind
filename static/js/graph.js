const canvas = document.getElementById("graphCanvas");
const ctx = canvas.getContext("2d");
const filter = document.getElementById("subjectFilter");
const btnReset = document.getElementById("btnReset");
const panel = document.getElementById("topicPanel");
const panelPlaceholder = panel.querySelector(".panel-placeholder");
const panelContent = panel.querySelector(".panel-content");

const COLORS = {
    "Mathematics": "#6366f1",
    "Physics": "#f87171",
    "Chemistry": "#34d399",
    "Biology": "#4ade80",
    "Chinese": "#a78bfa",
    "English": "#fbbf24",
    "History": "#c084fc",
    "Geography": "#22d3ee",
    "Politics": "#fb7185",
};

let nodes = [];
let edges = [];
let offsetX = 0, offsetY = 0, scale = 1;
let dragging = null, dragStartX, dragStartY;
let hoveredNode = null;
let selectedNode = null;
let mouseDownX = 0, mouseDownY = 0;
let ageLabels = [];

/* ---------- Resize ---------- */
function resize() {
    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}

/* ---------- Init ---------- */
function init() {
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;

    const subjects = [...new Set(topicsData.map(t => t.subject))].sort();
    const subjectCount = subjects.length;

    let minCentrality = Infinity, maxCentrality = -Infinity;
    topicsData.forEach(t => {
        const c = t.centrality || 0.5;
        minCentrality = Math.min(minCentrality, c);
        maxCentrality = Math.max(maxCentrality, c);
    });
    if (minCentrality === Infinity) { minCentrality = 0; maxCentrality = 1; }
    const centralityRange = Math.max(maxCentrality - minCentrality, 0.001);

    const marginX = w * 0.08;
    const usableW = w - marginX * 2;
    const subjectXTargets = {};
    subjects.forEach((s, i) => {
        const ratio = subjectCount === 1 ? 0.5 : i / (subjectCount - 1);
        subjectXTargets[s] = w * 0.5 + (ratio - 0.5) * usableW;
    });

    ageLabels = [];
    const centralityMarks = [0, 0.25, 0.5, 0.75, 1];
    centralityMarks.forEach(c => {
        const ratio = (c - minCentrality) / centralityRange;
        ageLabels.push({ age: c, y: h * 0.08 + (1 - ratio) * (h * 0.84), label: "C=" + c });
    });

    nodes = topicsData.map(t => {
        const centrality = t.centrality || 0.5;
        const subject = t.subject || "Unknown";
        const targetX = subjectXTargets[subject] || w / 2;
        const centralityRatio = (centrality - minCentrality) / centralityRange;
        const targetY = h * 0.08 + (1 - centralityRatio) * (h * 0.84);
        const jitterX = (Math.random() - 0.5) * (usableW / Math.max(subjectCount, 1)) * 0.35;
        const jitterY = (Math.random() - 0.5) * (h * 0.06);

        return {
            ...t,
            x: targetX + jitterX,
            y: targetY + jitterY,
            vx: 0, vy: 0,
            radius: 5,
            targetX: targetX,
            targetY: targetY,
            color: COLORS[t.subject] || "#94a3b8",
        };
    });

    const idMap = {};
    nodes.forEach((n, i) => idMap[n.id] = i);
    edges = depsData
        .filter(d => idMap[d.topicId] !== undefined && idMap[d.prerequisiteId] !== undefined)
        .map(d => ({ from: idMap[d.prerequisiteId], to: idMap[d.topicId], strength: d.strength, reason: d.reason }));

    filter.innerHTML = '<option value="all">All subjects</option>';
    subjects.forEach(s => {
        const opt = document.createElement("option");
        opt.value = s;
        opt.textContent = s;
        filter.appendChild(opt);
    });
}

/* ---------- Force simulation ---------- */
function simulate() {
    const k = 0.00006;
    const repulsion = 300;
    const damping = 0.78;
    const centralityForce = 0.004;
    const subjectForce = 0.0015;
    const centerForce = 0.00003;

    const w = canvas.clientWidth;
    const h = canvas.clientHeight;

    for (let i = 0; i < nodes.length; i++) {
        for (let j = i + 1; j < nodes.length; j++) {
            let dx = nodes[j].x - nodes[i].x;
            let dy = nodes[j].y - nodes[i].y;
            let dist = Math.sqrt(dx * dx + dy * dy) || 1;
            let force = repulsion / (dist * dist);
            let fx = (dx / dist) * force;
            let fy = (dy / dist) * force;
            nodes[i].vx -= fx;
            nodes[i].vy -= fy;
            nodes[j].vx += fx;
            nodes[j].vy += fy;
        }
    }

    edges.forEach(e => {
        let dx = nodes[e.to].x - nodes[e.from].x;
        let dy = nodes[e.to].y - nodes[e.from].y;
        let dist = Math.sqrt(dx * dx + dy * dy) || 1;
        let force = (dist - 55) * k;
        let fx = (dx / dist) * force;
        let fy = (dy / dist) * force;
        nodes[e.from].vx += fx;
        nodes[e.from].vy += fy;
        nodes[e.to].vx -= fx;
        nodes[e.to].vy -= fy;
    });

    nodes.forEach(n => {
        n.vy += (n.targetY - n.y) * centralityForce;
    });

    nodes.forEach(n => {
        n.vx += (n.targetX - n.x) * subjectForce;
    });

    const cx = w / 2;
    const cy = h / 2;
    nodes.forEach(n => {
        n.vx += (cx - n.x) * centerForce;
        n.vy += (cy - n.y) * centerForce * 0.2;
        n.vx *= damping;
        n.vy *= damping;
        n.x += n.vx;
        n.y += n.vy;
        if (n.x < 20) n.vx += 0.5;
        if (n.x > w - 20) n.vx -= 0.5;
        if (n.y < 20) n.vy += 0.5;
        if (n.y > h - 20) n.vy -= 0.5;
    });
}

/* ---------- Draw ---------- */
function draw() {
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    ctx.clearRect(0, 0, w, h);

    ctx.fillStyle = "rgba(255,255,255,0.35)";
    ctx.font = "500 11px Inter, sans-serif";
    ageLabels.forEach(al => {
        const screenY = al.y * scale + offsetY;
        ctx.fillText(al.label || "C=" + al.age, 14, screenY - 4);
    });

    ctx.save();
    ctx.translate(offsetX, offsetY);
    ctx.scale(scale, scale);

    const subjFilter = filter.value;
    const visible = new Set();
    nodes.forEach((n, i) => {
        if (subjFilter === "all" || n.subject === subjFilter) visible.add(i);
    });

    const selectedIdMap = {};
    nodes.forEach((n, i) => selectedIdMap[n.id] = i);
    const relatedNodes = new Set();
    const relatedEdges = new Set();
    let selectedIdx = -1;

    if (selectedNode) {
        selectedIdx = selectedIdMap[selectedNode.id];
        relatedNodes.add(selectedIdx);
        edges.forEach((e, ei) => {
            if (e.from === selectedIdx || e.to === selectedIdx) {
                relatedNodes.add(e.from);
                relatedNodes.add(e.to);
                relatedEdges.add(ei);
            }
        });
        edges.forEach((e, ei) => {
            if (relatedNodes.has(e.from) || relatedNodes.has(e.to)) {
                relatedNodes.add(e.from);
                relatedNodes.add(e.to);
                relatedEdges.add(ei);
            }
        });
    }

    ctx.lineWidth = 0.5;
    ageLabels.forEach(al => {
        ctx.beginPath();
        ctx.moveTo(0, al.y);
        ctx.lineTo(w, al.y);
        ctx.strokeStyle = "rgba(255,255,255,0.06)";
        ctx.stroke();
    });

    // Draw edges
    edges.forEach((e, ei) => {
        if (!visible.has(e.from) || !visible.has(e.to)) return;
        const isRelated = relatedEdges.has(ei);
        const isDirect = selectedIdx >= 0 && (e.from === selectedIdx || e.to === selectedIdx);

        ctx.beginPath();
        ctx.moveTo(nodes[e.from].x, nodes[e.from].y);
        ctx.lineTo(nodes[e.to].x, nodes[e.to].y);

        if (selectedNode && !isRelated) {
            ctx.strokeStyle = "rgba(255,255,255,0.02)";
            ctx.lineWidth = 0.3;
        } else if (isDirect) {
            ctx.strokeStyle = e.strength === "hard" ? "rgba(248,113,113,0.6)" : "rgba(251,191,36,0.5)";
            ctx.lineWidth = 1.8;
        } else if (isRelated) {
            ctx.strokeStyle = e.strength === "hard" ? "rgba(248,113,113,0.25)" : "rgba(251,191,36,0.18)";
            ctx.lineWidth = 1;
        } else {
            ctx.strokeStyle = e.strength === "hard" ? "rgba(248,113,113,0.12)" : "rgba(251,191,36,0.06)";
            ctx.lineWidth = 0.7;
        }
        ctx.stroke();
    });

    // Draw nodes
    nodes.forEach((n, i) => {
        if (!visible.has(i)) return;
        const isSelected = selectedNode && selectedNode.id === n.id;
        const isHovered = hoveredNode === i;
        const isRelated = relatedNodes.has(i);

        let r = n.radius;
        if (isSelected) r = 10;
        else if (isHovered || isRelated) r = 6;

        if (isSelected || isHovered) {
            ctx.shadowColor = n.color;
            ctx.shadowBlur = isSelected ? 28 : 14;
        } else if (isRelated) {
            ctx.shadowColor = n.color;
            ctx.shadowBlur = 8;
        } else {
            ctx.shadowColor = "transparent";
            ctx.shadowBlur = 0;
        }

        ctx.beginPath();
        ctx.arc(n.x, n.y, r, 0, 2 * Math.PI);

        if (selectedNode && !isRelated && !isHovered) {
            ctx.fillStyle = "rgba(255,255,255,0.08)";
        } else {
            ctx.fillStyle = n.color;
        }
        ctx.fill();

        if (isSelected) {
            ctx.shadowBlur = 0;
            ctx.beginPath();
            ctx.arc(n.x, n.y, r + 5, 0, 2 * Math.PI);
            ctx.strokeStyle = n.color;
            ctx.lineWidth = 1.2;
            ctx.globalAlpha = 0.4;
            ctx.stroke();
            ctx.globalAlpha = 1;
        }

        if (scale >= 1.8 && n.name) {
            ctx.shadowBlur = 0;
            ctx.font = "500 11px 'Noto Sans SC', 'PingFang SC', sans-serif";
            const textWidth = ctx.measureText(n.name).width;
            const padding = 6;
            if (selectedNode && !isRelated) {
                ctx.fillStyle = "rgba(255,255,255,0.15)";
            } else {
                ctx.fillStyle = "rgba(10,10,15,0.85)";
            }
            ctx.beginPath();
            ctx.roundRect(n.x + r + 6, n.y - 9, textWidth + padding * 2, 18, 4);
            ctx.fill();
            if (selectedNode && !isRelated) {
                ctx.fillStyle = "rgba(255,255,255,0.3)";
            } else {
                ctx.fillStyle = "#e8e8ec";
            }
            ctx.fillText(n.name, n.x + r + 6 + padding, n.y + 3);
        }
    });

    ctx.shadowBlur = 0;

    if (hoveredNode !== null && visible.has(hoveredNode)) {
        const n = nodes[hoveredNode];
        const pad = 6;
        const text = n.name;
        ctx.font = "500 12px Inter, sans-serif";
        const tw = ctx.measureText(text).width;

        ctx.fillStyle = "rgba(18,18,26,0.92)";
        ctx.beginPath();
        ctx.roundRect(n.x + 14, n.y - 10, tw + pad * 2, 20, 6);
        ctx.fill();

        ctx.fillStyle = "#e8e8ec";
        ctx.fillText(text, n.x + 14 + pad, n.y + 3);
    }

    ctx.restore();

    requestAnimationFrame(() => {
        if (hoveredNode === null && dragging === null) simulate();
        draw();
    });
}

/* ---------- Panel ---------- */
function showPanel(node) {
    selectedNode = node;
    panelPlaceholder.style.display = "none";
    panelContent.style.display = "block";

    const typeEl = document.getElementById("panelType");
    typeEl.textContent = node.type;
    typeEl.className = "panel-type type-" + node.type.toLowerCase();

    document.getElementById("panelName").textContent = node.name || "Unnamed";
    document.getElementById("panelSubject").textContent = node.subject;
    document.getElementById("panelDomain").textContent = node.domain || "";
    document.getElementById("panelGrade").textContent = node.age ? "Age " + node.age : "";
    document.getElementById("panelDesc").textContent = node.description || "";

    const evList = document.getElementById("panelEvidence");
    evList.innerHTML = "";
    (node.evidence || []).forEach(e => {
        const li = document.createElement("li");
        li.textContent = e;
        evList.appendChild(li);
    });

    const assessSec = document.getElementById("panelAssessSection");
    if (node.assessmentPrompt) {
        assessSec.style.display = "";
        document.getElementById("panelAssess").textContent = node.assessmentPrompt;
    } else {
        assessSec.style.display = "none";
    }

    const stdSec = document.getElementById("panelStandardsSection");
    const stdEl = document.getElementById("panelStandards");
    if (node.standards && node.standards.length) {
        stdSec.style.display = "";
        stdEl.innerHTML = "";
        node.standards.forEach(s => {
            const span = document.createElement("span");
            span.className = "standard-tag";
            span.textContent = s;
            stdEl.appendChild(span);
        });
    } else {
        stdSec.style.display = "none";
    }

    const idMap = {};
    nodes.forEach((n, i) => idMap[n.id] = i);

    const directPrereqs = {};
    const directDependents = {};
    depsData.forEach(d => {
        if (idMap[d.prerequisiteId] !== undefined) {
            if (!directPrereqs[d.topicId]) directPrereqs[d.topicId] = [];
            directPrereqs[d.topicId].push({ nodeId: d.prerequisiteId, dep: d });
        }
        if (idMap[d.topicId] !== undefined) {
            if (!directDependents[d.prerequisiteId]) directDependents[d.prerequisiteId] = [];
            directDependents[d.prerequisiteId].push({ nodeId: d.topicId, dep: d });
        }
    });

    function getAllPrereqs(nodeId, visited) {
        const result = [];
        const direct = directPrereqs[nodeId] || [];
        for (const p of direct) {
            if (visited.has(p.nodeId)) continue;
            visited.add(p.nodeId);
            result.push({ node: nodes[idMap[p.nodeId]], dep: p.dep });
            result.push(...getAllPrereqs(p.nodeId, visited));
        }
        return result;
    }

    function getAllDependents(nodeId, visited) {
        const result = [];
        const direct = directDependents[nodeId] || [];
        for (const d of direct) {
            if (visited.has(d.nodeId)) continue;
            visited.add(d.nodeId);
            result.push({ node: nodes[idMap[d.nodeId]], dep: d.dep });
            result.push(...getAllDependents(d.nodeId, visited));
        }
        return result;
    }

    const prereqs = getAllPrereqs(node.id, new Set());
    const dependents = getAllDependents(node.id, new Set());

    const prereqSec = document.getElementById("panelPrereqsSection");
    const prereqEl = document.getElementById("panelPrereqs");
    if (prereqs.length) {
        prereqSec.style.display = "";
        prereqEl.innerHTML = "";
        prereqs.forEach(p => {
            const a = document.createElement("a");
            a.className = "panel-dep-item";
            a.href = "#";
            a.innerHTML = '<span class="dep-str ' + p.dep.strength + '">' + p.dep.strength + "</span> " + p.node.name +
                (p.dep.reason ? '<span class="dep-rsn">' + p.dep.reason + "</span>" : "");
            a.onclick = e => { e.preventDefault(); showPanel(p.node); };
            prereqEl.appendChild(a);
        });
    } else {
        prereqSec.style.display = "none";
    }

    const depSec = document.getElementById("panelDependentsSection");
    const depEl = document.getElementById("panelDependents");
    if (dependents.length) {
        depSec.style.display = "";
        depEl.innerHTML = "";
        dependents.forEach(d => {
            const a = document.createElement("a");
            a.className = "panel-dep-item";
            a.href = "#";
            a.innerHTML = '<span class="dep-str ' + d.dep.strength + '">' + d.dep.strength + "</span> " + d.node.name +
                (d.dep.reason ? '<span class="dep-rsn">' + d.dep.reason + "</span>" : "");
            a.onclick = e => { e.preventDefault(); showPanel(d.node); };
            depEl.appendChild(a);
        });
    } else {
        depSec.style.display = "none";
    }

    document.getElementById("panelLink").href = "/topic/" + node.id;
}

function hidePanel() {
    selectedNode = null;
    panelContent.style.display = "none";
    panelPlaceholder.style.display = "flex";
}

/* ---------- Events ---------- */
canvas.addEventListener("mousedown", e => {
    mouseDownX = e.offsetX;
    mouseDownY = e.offsetY;
    const mx = (e.offsetX - offsetX) / scale;
    const my = (e.offsetY - offsetY) / scale;
    for (let i = nodes.length - 1; i >= 0; i--) {
        const dx = nodes[i].x - mx;
        const dy = nodes[i].y - my;
        if (dx * dx + dy * dy < 120) {
            dragging = i;
            dragStartX = e.offsetX;
            dragStartY = e.offsetY;
            return;
        }
    }
    dragging = "__pan";
    dragStartX = e.offsetX;
    dragStartY = e.offsetY;
});

canvas.addEventListener("mousemove", e => {
    if (dragging === "__pan") {
        offsetX += e.offsetX - dragStartX;
        offsetY += e.offsetY - dragStartY;
        dragStartX = e.offsetX;
        dragStartY = e.offsetY;
        return;
    }
    if (dragging !== null) {
        nodes[dragging].x += (e.offsetX - dragStartX) / scale;
        nodes[dragging].y += (e.offsetY - dragStartY) / scale;
        nodes[dragging].vx = 0;
        nodes[dragging].vy = 0;
        dragStartX = e.offsetX;
        dragStartY = e.offsetY;
        return;
    }
    const mx = (e.offsetX - offsetX) / scale;
    const my = (e.offsetY - offsetY) / scale;
    hoveredNode = null;
    for (let i = nodes.length - 1; i >= 0; i--) {
        const dx = nodes[i].x - mx;
        const dy = nodes[i].y - my;
        if (dx * dx + dy * dy < 120) { hoveredNode = i; break; }
    }
    canvas.style.cursor = hoveredNode !== null ? "pointer" : "grab";
});

canvas.addEventListener("mouseup", e => {
    const moved = Math.abs(e.offsetX - mouseDownX) + Math.abs(e.offsetY - mouseDownY);
    if (moved < 5 && hoveredNode !== null) {
        showPanel(nodes[hoveredNode]);
    }
    dragging = null;
});

canvas.addEventListener("mouseleave", () => { dragging = null; hoveredNode = null; });

canvas.addEventListener("wheel", e => {
    e.preventDefault();
    const delta = e.deltaY > 0 ? 0.9 : 1.1;
    scale *= delta;
    scale = Math.max(0.3, Math.min(scale, 4));
    offsetX = e.offsetX - (e.offsetX - offsetX) * delta;
    offsetY = e.offsetY - (e.offsetY - offsetY) * delta;
}, { passive: false });

document.getElementById("panelClose").addEventListener("click", hidePanel);

btnReset.addEventListener("click", () => {
    scale = 1; offsetX = 0; offsetY = 0;
    init();
});

/* ---------- Boot ---------- */
resize();
window.addEventListener("resize", () => { resize(); init(); });
init();
draw();
