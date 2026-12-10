// Build the NimbusDesk presentation (Group 12).
// Run from this folder:  npm install && npm run build
// Writes NimbusDesk_Group12.pptx. One function per slide.
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require("./apply_theme.js");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");

let OUT = path.join(__dirname, "NimbusDesk_Group12.pptx");

// --------------------------------------------------------------------------- theme
// Palettes. accent1-4 are the ticket-urgency colours (Critical, High, Medium, Low), accent2 doubles as the
// deck's sharp accent, accent5 is agents, accent6 is a raised card on dark backgrounds.
// "dark": true makes every slide dark; otherwise content slides are white. "cardInkDark" puts dark text on
// the coloured ticket cards (for pastel palettes).
const PALETTES = {
  midnightAmber: { label: "Midnight Amber", dark: true, cardInkDark: true, accentBar: true, colors: {
    dk1: "0B1324", lt1: "F5F7FA", dk2: "0B1324", lt2: "FCD9A0", accent1: "F87171", accent2: "F5A524",
    accent3: "60A5FA", accent4: "94A3B8", accent5: "2DD4BF", accent6: "17233B", hlink: "F5A524", folHlink: "94A3B8" } },
  midnight: { label: "Midnight Navy", dark: false, cardInkDark: false, colors: {
    dk1: "1B2233", lt1: "FFFFFF", dk2: "14213D", lt2: "CADCFC", accent1: "E4572E", accent2: "F2A541",
    accent3: "4C8DD6", accent4: "8A94A6", accent5: "3BA99C", accent6: "1F3055", hlink: "4C8DD6", folHlink: "8A94A6" } },
  midnightDark: { label: "Midnight Navy (all dark)", dark: true, cardInkDark: false, colors: {
    dk1: "1B2233", lt1: "FFFFFF", dk2: "14213D", lt2: "CADCFC", accent1: "E4572E", accent2: "F2A541",
    accent3: "4C8DD6", accent4: "8A94A6", accent5: "3BA99C", accent6: "1F3055", hlink: "4C8DD6", folHlink: "8A94A6" } },
  tokyoNight: { label: "Tokyo Night", dark: true, cardInkDark: true, colors: {
    dk1: "1A1B26", lt1: "C0CAF5", dk2: "1A1B26", lt2: "A9B1D6", accent1: "F7768E", accent2: "FF9E64",
    accent3: "7AA2F7", accent4: "868BB0", accent5: "9ECE6A", accent6: "24283B", hlink: "7AA2F7", folHlink: "868BB0" } },
  nightOwl: { label: "Night Owl", dark: true, cardInkDark: true, colors: {
    dk1: "011627", lt1: "D6DEEB", dk2: "011627", lt2: "9FB4C8", accent1: "EF5350", accent2: "F78C6C",
    accent3: "82AAFF", accent4: "7E97AC", accent5: "7FDBCA", accent6: "0B2942", hlink: "82AAFF", folHlink: "7E97AC" } },
  synthwave: { label: "SynthWave '84", dark: true, cardInkDark: true, colors: {
    dk1: "262335", lt1: "F0EFF1", dk2: "262335", lt2: "B6B1D6", accent1: "FE4450", accent2: "FF8B39",
    accent3: "36F9F6", accent4: "848BBD", accent5: "FF7EDB", accent6: "34294F", hlink: "36F9F6", folHlink: "848BBD" } },
  dracula: { label: "Dracula", dark: true, cardInkDark: true, colors: {
    dk1: "282A36", lt1: "F8F8F2", dk2: "282A36", lt2: "BD93F9", accent1: "FF5555", accent2: "FFB86C",
    accent3: "8BE9FD", accent4: "8C96C4", accent5: "50FA7B", accent6: "44475A", hlink: "8BE9FD", folHlink: "8C96C4" } },
  nord: { label: "Nord", dark: true, cardInkDark: true, colors: {
    dk1: "2E3440", lt1: "ECEFF4", dk2: "2E3440", lt2: "88C0D0", accent1: "BF616A", accent2: "EBCB8B",
    accent3: "81A1C1", accent4: "93A1B8", accent5: "A3BE8C", accent6: "3B4252", hlink: "88C0D0", folHlink: "93A1B8" } },
  catppuccin: { label: "Catppuccin Mocha", dark: true, cardInkDark: true, colors: {
    dk1: "1E1E2E", lt1: "CDD6F4", dk2: "1E1E2E", lt2: "B4BEFE", accent1: "F38BA8", accent2: "FAB387",
    accent3: "89B4FA", accent4: "9399B2", accent5: "A6E3A1", accent6: "313244", hlink: "89B4FA", folHlink: "9399B2" } },
};
const PALETTE = PALETTES[process.env.DECK_PALETTE || "midnight"];
if (!PALETTE) throw new Error("Unknown DECK_PALETTE " + process.env.DECK_PALETTE);
if (process.env.DECK_OUT) OUT = process.env.DECK_OUT;

const THEME = { name: "NimbusDesk", headFontFace: "Cambria", bodyFontFace: "Calibri", colors: PALETTE.colors };

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333" x 7.5"
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "NimbusDesk Queueing Simulation";
pres.author = "Group 12";
const C = pres.SchemeColor;
// Colour roles, so one switch turns content slides dark.
const R = {
  bg: PALETTE.dark ? C.text2 : C.background1,          // content slide background
  ink: PALETTE.dark ? C.background1 : C.text1,         // content text
  panel: PALETTE.dark ? C.accent6 : C.background2,     // tinted panels
  panelTransparency: PALETTE.dark ? 0 : 65,
  bar: PALETTE.accentBar ? C.accent2 : PALETTE.dark ? C.accent6 : C.text2, // highlight bars
  barLabel: PALETTE.accentBar ? C.text2 : C.accent2,
  barInk: PALETTE.accentBar ? C.text2 : C.background1,
  iconHex: PALETTE.dark ? PALETTE.colors.accent6 : PALETTE.colors.dk2,
  cardInk: PALETTE.cardInkDark ? C.text2 : C.background1,
};

// --------------------------------------------------------------------------- layouts
pres.defineSlideMaster({
  title: "TITLE_DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.35, w: 6.9, h: 2.0,
      fontFace: THEME.headFontFace, fontSize: 60, color: C.background1, align: "left", valign: "top",
      margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.75, w: 6.4, h: 1.1,
      fontFace: THEME.bodyFontFace, fontSize: 20, italic: true, color: C.background2, align: "left", valign: "top",
      margin: 0 }, text: "" } },
  ],
});

pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: R.bg },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 0.45, w: 11.73, h: 0.8,
      fontFace: THEME.headFontFace, fontSize: 36, bold: true, color: R.ink, align: "left", valign: "middle",
      margin: 0 }, text: "" } },
    { text: { text: "NimbusDesk Queueing Simulation  \u00b7  Group 12",
      options: { x: 0.8, y: 7.0, w: 6.0, h: 0.3, margin: 0, fontSize: 10, color: C.accent4, valign: "top" } } },
  ],
  slideNumber: { x: 12.03, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent4, align: "right", margin: 0 },
});

// --------------------------------------------------------------------------- helpers
function label(slide, text, x, y, w, name) {
  slide.addText(text, { x, y, w, h: 0.35, margin: 0, fontSize: 13, bold: true, color: C.accent2,
    isTextBox: true, objectName: name });
}

// react-icons -> PNG data URI (hex colour only).
async function iconPng(name, hex) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(fa[name], { color: "#" + hex, size: 256 }));
  const buf = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

// Icon in a filled circle.
async function iconCircle(slide, name, x, y, d, fill, objectName) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" },
    objectName: objectName + " circle" });
  const pad = d * 0.25;
  slide.addImage({ data: await iconPng(name, "FFFFFF"), x: x + pad, y: y + pad, w: d - 2 * pad, h: d - 2 * pad,
    altText: objectName, objectName: objectName + " icon" });
}

// The deck's motif: a rounded ticket card in its urgency colour.
function ticketCard(slide, x, y, w, h, fill, ink, id, urgency) {
  slide.addText([
    { text: id + "  ", options: { bold: true, fontSize: 16 } },
    { text: urgency, options: { fontSize: 14 } },
  ], { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.12, x, y, w, h, fill: { color: fill },
    // margin order in pptxgenjs is [left, right, bottom, top], in points
    color: ink, valign: "middle", margin: [16, 0, 0, 0], objectName: `Ticket card ${urgency}` });
}

// --------------------------------------------------------------------------- slides
function slideTitle() {
  pres.addSection({ title: "Introduction" });
  const s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Introduction" });

  label(s, "GROUP 12", 0.8, 0.85, 6.5, "Group label");
  s.addText([
    { text: "NimbusDesk", options: { bold: true, breakLine: true } },
    { text: "Queueing Simulation", options: { fontSize: 40, color: C.background2 } },
  ], { placeholder: "title" });
  s.addText("Which queueing algorithm should NimbusDesk use to best meet its service criteria?",
    { placeholder: "body" });

  // Right: a queue of ticket cards flowing to a free agent.
  const cards = [[C.accent1, R.cardInk, "T07", "Critical"], [C.accent2, C.text2, "T12", "High"],
    [C.accent3, R.cardInk, "T03", "Medium"], [C.accent4, R.cardInk, "T15", "Low"]];
  cards.forEach(([fill, ink, id, urg], i) => {
    ticketCard(s, 7.55 + (i === 0 ? 0.35 : 0), 1.15 + i * 0.8, 2.7, 0.6, fill, ink, id, urg);
  });
  s.addText("Queue", { x: 7.55, y: 4.4, w: 3.0, h: 0.3, margin: 0, fontSize: 12, color: C.background2,
    isTextBox: true, objectName: "Queue caption" });
  s.addShape(pres.shapes.RIGHT_ARROW, { x: 10.75, y: 1.27, w: 0.6, h: 0.36, fill: { color: C.accent2 },
    line: { type: "none" }, objectName: "Next-ticket arrow" });
  s.addText("Agent", { shape: pres.shapes.OVAL, x: 11.5, y: 0.95, w: 1.0, h: 1.0, fill: { color: C.accent5 },
    color: R.cardInk, bold: true, fontSize: 14, align: "center", valign: "middle", margin: 0,
    objectName: "Agent" });
  s.addText("free, picks next", { x: 11.1, y: 2.05, w: 1.8, h: 0.3, margin: 0, fontSize: 12,
    color: C.background2, align: "center", isTextBox: true, objectName: "Agent caption" });

  // Bottom: group members as name chips.
  label(s, "GROUP MEMBERS", 0.8, 5.55, 6.0, "Members label");
  ["Nayan Reddy", "Rulon Menezes", "Aryan Wankhede", "Harshit Chhoker", "Skandaj Shet"].forEach((name, i) => {
    s.addText(name, { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.27, x: 0.8 + i * 2.38, y: 6.0,
      w: 2.2, h: 0.55, fill: { color: C.accent6 }, color: C.background1, fontSize: 15, align: "center",
      valign: "middle", margin: 0, objectName: `Member ${i + 1}` });
  });

  s.addNotes("Introduce the team (Group 12) and the project. NimbusDesk is a small support team with a few "
    + "agents and a constant stream of tickets. Our question: which queueing algorithm should NimbusDesk use "
    + "to best meet its service criteria, and how can we show that the choice is right?");
}

async function slideProblem() {
  pres.addSection({ title: "1. Problem statement" });
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "1. Problem statement" });
  s.addText("Problem statement", { placeholder: "title" });

  // Left: the problem in our own words, then the constraints.
  s.addText("NimbusDesk's small support team gets tickets all day, from quick questions to urgent outages. "
    + "With only a few agents, each free agent has to choose which ticket to pick next. "
    + "A bad pick leaves urgent problems waiting.",
    { x: 0.8, y: 1.5, w: 6.0, h: 1.3, margin: 0, fontSize: 16, color: R.ink, valign: "top",
      isTextBox: true, objectName: "Problem statement" });

  label(s, "CONSTRAINTS", 0.8, 3.0, 6.0, "Constraints label");
  const constraints = [
    ["FaUserFriends", "A small, fixed team of agents"],
    ["FaStream", "Tickets arrive over time, not all at the start"],
    ["FaTags", "Every ticket has an urgency and a category"],
    ["FaCoffee", "Agents go on breaks, log off and change shifts"],
  ];
  for (let i = 0; i < constraints.length; i++) {
    const [icon, txt] = constraints[i];
    const y = 3.45 + i * 0.6;
    await iconCircle(s, icon, 0.8, y, 0.45, R.iconHex, `Constraint ${i + 1}`);
    s.addText(txt, { x: 1.45, y, w: 5.35, h: 0.45, margin: 0, fontSize: 16, color: R.ink, valign: "middle",
      isTextBox: true, objectName: `Constraint ${i + 1}` });
  }

  // Right: the service criteria that define "best", with their default weights.
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.2, y: 1.5, w: 5.33, h: 4.2, rectRadius: 0.12,
    fill: { color: R.panel, transparency: R.panelTransparency }, line: { type: "none" }, objectName: "Criteria panel" });
  label(s, "SERVICE CRITERIA: WHAT \u201cBEST\u201d MEANS", 7.5, 1.7, 4.9, "Criteria label");
  const criteria = [
    ["30%", "Critical response", "Every Critical ticket picked up within 15 min"],
    ["25%", "SLA compliance", "Picked up within target: 15 / 60 / 240 / 480 min"],
    ["15%", "No starvation", "No Low ticket left waiting for hours"],
    ["10%", "Fairness", "Similar tickets wait similar times"],
    ["10%", "Throughput", "Every ticket finished by the end of the day"],
    ["10%", "Utilisation", "Agents busy about 85% of their time"],
  ];
  criteria.forEach(([w, name, desc], i) => {
    const y = 2.12 + i * 0.58;
    s.addText(w, { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.2, x: 7.5, y: y + 0.07, w: 0.75, h: 0.4,
      fill: { color: C.accent2 }, color: C.text2, bold: true, fontSize: 14, align: "center", valign: "middle",
      margin: 0, objectName: `Weight ${name}` });
    s.addText([
      { text: name, options: { bold: true, fontSize: 15, breakLine: true } },
      { text: desc, options: { fontSize: 14 } },
    ], { x: 8.45, y, w: 3.95, h: 0.55, margin: 0, color: R.ink, valign: "middle", isTextBox: true,
      objectName: `Criterion ${name}` });
  });
  s.addText("Weights are tunable. Together they give a 0\u2013100 Fitness Score (grade A\u2013F).",
    { x: 7.2, y: 5.8, w: 5.33, h: 0.35, margin: 0, fontSize: 12, italic: true, color: C.accent4,
      isTextBox: true, objectName: "Criteria caption" });

  // Bottom: the question we answer.
  s.addText([
    { text: "OUR QUESTION   ", options: { bold: true, fontSize: 14, color: R.barLabel } },
    { text: "Which queueing algorithm best meets these criteria on NimbusDesk's own traffic?",
      options: { fontSize: 18, color: R.barInk } },
  ], { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.12, x: 0.8, y: 6.25, w: 11.73, h: 0.55,
    fill: { color: R.bar }, valign: "middle", margin: [18, 18, 0, 0], objectName: "Our question" });

  s.addNotes("Problem in our own words: a few fixed agents, tickets arriving all day with an urgency and a "
    + "category, and agents whose availability changes. The decision is which waiting ticket a free agent takes "
    + "next. 'Best' is not obvious, so we define it as six service criteria with weights NimbusDesk can change: "
    + "Critical response 30%, SLA compliance 25% (targets 15, 60, 240, 480 minutes to pickup), no starvation 15%, "
    + "fairness 10%, throughput 10% and utilisation 10%. These combine into a 0-100 Fitness Score.");
}

async function slideAssumptions() {
  pres.addSection({ title: "2. Assumptions" });
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "2. Assumptions" });
  s.addText("Assumptions", { placeholder: "title" });

  // Left: what we simplified.
  label(s, "WHAT WE SIMPLIFIED", 0.8, 1.5, 6.5, "Simplified label");
  const simplified = [
    ["FaClock", "Time in minutes", "We replay one working day, with every time in minutes."],
    ["FaStopwatch", "Handle time is known", "Each ticket takes a fixed number of minutes to solve."],
    ["FaUserClock", "One ticket at a time", "An agent finishes a ticket before the next, even if a break is due."],
    ["FaUserCog", "Skills matter", "Agents only take tickets they are skilled for (can be switched off)."],
    ["FaCalendarAlt", "Planned roster", "Shifts, breaks and log-offs are known in advance."],
  ];
  for (let i = 0; i < simplified.length; i++) {
    const [icon, head, desc] = simplified[i];
    const y = 2.0 + i * 0.85;
    await iconCircle(s, icon, 0.8, y + 0.05, 0.48, R.iconHex, `Simplified ${i + 1}`);
    s.addText([
      { text: head, options: { bold: true, fontSize: 16, breakLine: true } },
      { text: desc, options: { fontSize: 14 } },
    ], { x: 1.5, y, w: 6.1, h: 0.62, margin: 0, color: R.ink, valign: "middle", isTextBox: true,
      objectName: `Simplified ${head}` });
  }

  // Right: what we left out.
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.15, y: 1.5, w: 4.38, h: 4.5, rectRadius: 0.12,
    fill: { color: R.panel, transparency: R.panelTransparency }, line: { type: "none" }, objectName: "Left-out panel" });
  label(s, "WHAT WE LEFT OUT", 8.45, 1.72, 3.9, "Left-out label");
  const leftOut = [
    "Customers giving up or cancelling",
    "Re-opened or duplicate tickets",
    "Agents working at different speeds",
    "A live system (we test simulated days)",
  ];
  for (let i = 0; i < leftOut.length; i++) {
    const y = 2.4 + i * 0.95;
    await iconCircle(s, "FaTimes", 8.45, y + 0.08, 0.4, PALETTE.colors.accent1, `Left out ${i + 1}`);
    s.addText(leftOut[i], { x: 9.05, y, w: 3.25, h: 0.56, margin: 0, fontSize: 15, color: R.ink,
      valign: "middle", isTextBox: true, objectName: `Left out ${i + 1}` });
  }

  s.addNotes("To make the problem solvable in the time we had, we simplified a few things. Time is in minutes "
    + "over one working day. Each ticket's handling time is known. An agent works one ticket at a time and never "
    + "stops halfway, so a due break starts after the current ticket. Agents only take tickets in their skill "
    + "areas, which can be switched off. Shifts and breaks are planned in advance. We left out customers giving up, "
    + "re-opened or duplicate tickets, agents working at different speeds, and running as a live system.");
}

// Flowchart helpers ---------------------------------------------------------
function fcBox(slide, x, y, w, h, text, { fill, ink, radius = 0.1, line, name, bold = false }) {
  slide.addText(text, { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: radius, x, y, w, h,
    fill: fill ? { color: fill.color, transparency: fill.transparency || 0 } : { type: "none" },
    line: line || { type: "none" }, color: ink, fontSize: 14, bold, align: "center", valign: "middle",
    margin: [6, 6, 4, 4], objectName: name });
}
function fcDiamond(slide, x, y, w, h, text, name) {
  slide.addText(text, { shape: pres.shapes.DIAMOND, x, y, w, h,
    fill: { color: C.accent2, transparency: 78 }, line: { color: C.accent2, width: 1.5 },
    color: R.ink, fontSize: 14, bold: true, align: "center", valign: "middle", margin: 0, objectName: name });
}
// Connector through a list of [x, y] points; arrowhead on the last segment.
function fcPath(slide, pts, name) {
  for (let i = 0; i < pts.length - 1; i++) {
    const [x1, y1] = pts[i], [x2, y2] = pts[i + 1];
    slide.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2),
      w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), flipH: x2 < x1, flipV: y2 < y1,
      line: { color: C.accent4, width: 1.75, endArrowType: i === pts.length - 2 ? "triangle" : undefined },
      objectName: `${name} ${i + 1}` });
  }
}
function fcLabel(slide, text, x, y, name, align = "left", w = 1.6) {
  slide.addText(text, { x, y, w, h: 0.28, margin: 0, fontSize: 12, italic: true, color: C.accent4,
    align, isTextBox: true, objectName: name });
}

function slideDecomposition() {
  pres.addSection({ title: "3. Decomposition" });
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "3. Decomposition" });
  s.addText("Decomposition", { placeholder: "title" });

  // Top: the system, broken into five parts. The algorithm is the swappable plug-in.
  const parts = ["Ticket data", "Simulation engine", "Queue algorithm", "Metrics & score", "Dashboard"];
  parts.forEach((t, i) => {
    const x = 0.8 + i * 2.42, algo = i === 2;
    s.addText(t, { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.3, x, y: 1.45, w: 2.05, h: 0.55,
      fill: algo ? { color: C.accent2 } : { type: "none" }, line: algo ? { type: "none" } : { color: C.text2, width: 1.25 },
      color: algo ? C.text2 : R.ink, bold: true, fontSize: 14, align: "center", valign: "middle", margin: 0,
      objectName: `Part ${t}` });
    if (i < parts.length - 1) {
      s.addShape(pres.shapes.LINE, { x: x + 2.05, y: 1.725, w: 0.37, h: 0, objectName: `Part arrow ${i + 1}`,
        line: { color: C.accent4, width: 1.75, endArrowType: "triangle" } });
    }
  });
  fcLabel(s, "plug-in: swap it to test another", 5.64, 2.04, "Plug-in caption", "left", 3.0);

  // Flowchart: how one simulated day runs.
  const navy = { color: C.text2 };
  const tint = { color: R.panel, transparency: R.panelTransparency };
  fcBox(s, 0.8, 2.75, 1.7, 0.95, "Load the day: tickets, shifts, breaks",
    { fill: navy, ink: C.background1, radius: 0.5, name: "Start" });
  fcDiamond(s, 2.88, 2.6, 1.9, 1.25, "Events left?", "Decision events left");
  fcBox(s, 5.16, 2.75, 2.0, 0.95, "Jump the clock to the next event", { fill: tint, ink: R.ink, name: "Jump clock" });
  fcBox(s, 7.54, 2.75, 2.3, 0.95, "Tickets join the queue; agents come and go",
    { fill: tint, ink: R.ink, name: "Apply events" });
  fcDiamond(s, 10.22, 2.55, 2.3, 1.35, "Free agent and a waiting ticket?", "Decision dispatch");

  fcBox(s, 2.63, 4.75, 2.4, 0.95, "Day over: work out the metrics and score",
    { fill: navy, ink: C.background1, radius: 0.5, name: "End" });
  fcBox(s, 10.22, 4.75, 2.3, 0.95, "Algorithm picks the next ticket",
    { fill: { color: C.accent2 }, ink: C.text2, bold: true, name: "Algorithm picks" });
  fcBox(s, 7.54, 4.75, 2.3, 0.95, "Agent starts it; its finish time is scheduled",
    { fill: tint, ink: R.ink, name: "Agent starts" });

  fcPath(s, [[2.5, 3.225], [2.88, 3.225]], "Start to events");
  fcPath(s, [[4.78, 3.225], [5.16, 3.225]], "Events yes");
  fcLabel(s, "yes", 4.82, 2.9, "Label events yes");
  fcPath(s, [[7.16, 3.225], [7.54, 3.225]], "Jump to apply");
  fcPath(s, [[9.84, 3.225], [10.22, 3.225]], "Apply to dispatch");
  fcPath(s, [[3.83, 3.85], [3.83, 4.75]], "Events no");
  fcLabel(s, "no", 3.95, 4.15, "Label events no");
  fcPath(s, [[11.37, 3.9], [11.37, 4.75]], "Dispatch yes");
  fcLabel(s, "yes", 11.49, 4.15, "Label dispatch yes");
  fcPath(s, [[10.22, 5.225], [9.84, 5.225]], "Algorithm to agent");
  fcPath(s, [[8.69, 4.75], [8.69, 4.3], [10.8, 4.3], [10.8, 3.6]], "Next free agent");
  fcLabel(s, "next free agent", 8.79, 4.0, "Label next agent");
  fcPath(s, [[11.37, 2.55], [11.37, 2.42], [3.83, 2.42], [3.83, 2.6]], "Dispatch no");
  fcLabel(s, "no: back to the clock", 9.2, 2.1, "Label dispatch no", "right", 2.0);

  s.addNotes("We broke the problem into five parts: ticket data, a simulation engine, the queue algorithm, metrics, "
    + "and a dashboard. Only the algorithm changes between runs, so it is a plug-in. The flowchart shows how one "
    + "simulated day runs: load the day, jump the clock from event to event, apply each event, and whenever an agent "
    + "is free and tickets are waiting, ask the algorithm which ticket comes next. When no events are left, the day "
    + "is over and we compute the metrics and the Fitness Score.");
}

async function slideAlgorithms() {
  pres.addSection({ title: "4. Algorithms" });
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "4. Algorithms" });
  s.addText("Five algorithms, one decision", { placeholder: "title" });

  label(s, "ALGORITHM AND ITS RULE", 1.5, 1.5, 4.4, "Rule header");
  label(s, "GOOD AT", 6.2, 1.5, 3.0, "Good header");
  label(s, "WATCH OUT FOR", 9.5, 1.5, 3.0, "Watch header");
  const rows = [
    ["FaListOl", "FIFO", "Oldest ticket first", "Simple, and fair by arrival time", "Ignores urgency, so Criticals wait"],
    ["FaExclamationTriangle", "Strict Priority", "Most urgent ticket first", "Critical tickets served fast",
      "Low tickets can wait for hours"],
    ["FaHourglassHalf", "Priority with Aging", "Urgency points + 2 points per minute waited",
      "Urgent first, yet old tickets still rise", "The aging rate needs tuning"],
    ["FaCalendarCheck", "SLA / Earliest Deadline", "Ticket closest to missing its SLA first",
      "Aims straight at the SLA targets", "Same as Strict on quiet days"],
    ["FaBolt", "Shortest Job First", "Quickest ticket first", "Clears the most tickets",
      "Ignores urgency; long jobs wait"],
  ];
  for (let i = 0; i < rows.length; i++) {
    const [icon, name, rule, good, watch] = rows[i];
    const y = 1.95 + i * 0.92;
    await iconCircle(s, icon, 0.8, y + 0.12, 0.5, R.iconHex, `Algorithm ${i + 1}`);
    s.addText([
      { text: name, options: { bold: true, fontSize: 16, breakLine: true } },
      { text: rule, options: { fontSize: 14 } },
    ], { x: 1.5, y, w: 4.4, h: 0.75, margin: 0, color: R.ink, valign: "middle", isTextBox: true,
      objectName: `Algorithm ${name}` });
    s.addText(good, { x: 6.2, y, w: 3.0, h: 0.75, margin: 0, fontSize: 15, color: R.ink, valign: "middle",
      isTextBox: true, objectName: `Good ${name}` });
    s.addText(watch, { x: 9.5, y, w: 3.03, h: 0.75, margin: 0, fontSize: 15, color: R.ink, valign: "middle",
      isTextBox: true, objectName: `Watch ${name}` });
    if (i < rows.length - 1) {
      s.addShape(pres.shapes.LINE, { x: 0.8, y: y + 0.84, w: 11.73, h: 0, line: { color: C.accent4, width: 0.5 },
        objectName: `Row divider ${i + 1}` });
    }
  }

  s.addNotes("All five algorithms answer the same question: an agent is free, which waiting ticket do they take? "
    + "FIFO takes the oldest ticket: simple and fair by arrival, but it ignores urgency. Strict Priority always takes "
    + "the most urgent ticket, so Criticals are fast, but Low tickets can wait for hours. Priority with Aging gives "
    + "each ticket urgency points plus 2 points for every minute it has waited, so urgent tickets still come first "
    + "but old tickets slowly rise. SLA / Earliest Deadline First takes the ticket closest to missing its SLA; on a "
    + "quiet day it behaves exactly like Strict Priority. Shortest Job First takes the quickest ticket, which clears "
    + "the most tickets but ignores urgency. Each has a strength and a weakness, so we need a fair way to compare them.");
}

// One flowchart slide per algorithm. Same frame for all five; only the amber steps change.
async function flowStep(slide, x, y, w, h, icon, text, sub, style, name) {
  const st = {
    navy: { fill: { color: C.text2 }, ink: C.background1, iconHex: "FFFFFF", radius: 0.3 },
    tint: { fill: { color: R.panel, transparency: R.panelTransparency }, ink: R.ink, iconHex: PALETTE.colors.dk2, radius: 0.12 },
    amber: { fill: { color: C.accent2 }, ink: C.text2, iconHex: PALETTE.colors.dk2, radius: 0.12 },
  }[style];
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: st.radius, fill: st.fill,
    line: { type: "none" }, objectName: name });
  slide.addImage({ data: await iconPng(icon, st.iconHex), x: x + w / 2 - 0.22, y: y + 0.18, w: 0.44, h: 0.44,
    altText: text, objectName: name + " icon" });
  const runs = [{ text, options: { bold: true, fontSize: 15, breakLine: !!sub } }];
  if (sub) runs.push({ text: sub, options: { fontSize: 12 } });
  slide.addText(runs, { x: x + 0.12, y: y + 0.68, w: w - 0.24, h: h - 0.78, margin: 0, color: st.ink,
    align: "center", valign: "top", isTextBox: true, objectName: name + " text" });
}

async function slideAlgoFlow(cfg) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "4. Algorithms" });
  s.addText(cfg.title, { placeholder: "title" });
  s.addText(cfg.rule, { x: 0.8, y: 1.3, w: 11.73, h: 0.4, margin: 0, fontSize: 18, color: R.ink, isTextBox: true,
    objectName: "Rule" });

  const y = 2.45, h = 1.75, mid = y + h / 2;
  await flowStep(s, 0.8, y, 1.7, h, "FaUserCheck", "An agent is free", null, "navy", "Start");
  fcPath(s, [[2.5, mid], [2.85, mid]], "Arrow 1");
  await flowStep(s, 2.85, y, 1.9, h, "FaFilter", "Find waiting tickets they can handle", null, "tint", "Filter");
  fcPath(s, [[4.75, mid], [5.1, mid]], "Arrow 2");
  fcDiamond(s, 5.1, mid - 0.65, 1.3, 1.3, "Any?", "Decision any");
  fcPath(s, [[6.4, mid], [6.85, mid]], "Arrow yes");
  fcLabel(s, "yes", 6.45, mid - 0.32, "Label yes");

  // The algorithm's own steps, in amber.
  if (cfg.steps.length === 1) {
    const [icon, text, sub] = cfg.steps[0];
    await flowStep(s, 6.85, y, 3.6, h, icon, text, sub, "amber", "Rule step");
  } else {
    const [[i1, t1, s1], [i2, t2, s2]] = cfg.steps;
    await flowStep(s, 6.85, y, 1.65, h, i1, t1, s1, "amber", "Rule step 1");
    fcPath(s, [[8.5, mid], [8.8, mid]], "Arrow rule");
    await flowStep(s, 8.8, y, 1.65, h, i2, t2, s2, "amber", "Rule step 2");
  }
  fcPath(s, [[10.45, mid], [10.8, mid]], "Arrow 3");
  await flowStep(s, 10.8, y, 1.73, h, "FaHandPointRight", "The agent takes that ticket", null, "navy", "End");

  // No ticket: wait.
  fcPath(s, [[5.75, mid + 0.65], [5.75, 4.95]], "Arrow no");
  fcLabel(s, "no", 5.87, mid + 0.75, "Label no");
  await flowStep(s, 4.8, 4.95, 1.9, 1.4, "FaHourglassHalf", "Wait for the next event", null, "tint", "Wait");

  // Tie-breaker, under the algorithm's steps.
  s.addText([
    { text: "TIE?  ", options: { bold: true, color: C.accent2, fontSize: 13 } },
    { text: cfg.tie, options: { fontSize: 14, color: R.ink } },
  ], { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.12, x: 6.85, y: 4.95, w: 5.68, h: 0.6,
    fill: { type: "none" }, line: { color: C.accent2, width: 1.25, dashType: "dash" }, valign: "middle",
    margin: [12, 12, 0, 0], objectName: "Tie-breaker" });
  if (cfg.key) {
    s.addText(cfg.key, { x: 6.85, y: 5.7, w: 5.68, h: 0.35, margin: 0, fontSize: 13, italic: true, color: C.accent4,
      isTextBox: true, objectName: "Key" });
  }

  s.addNotes(cfg.notes);
}

async function slideAlgoFlows() {
  const flows = [
    { title: "FIFO: oldest ticket first", rule: "Serve tickets in the order they arrived, like a queue at a counter.",
      steps: [["FaListOl", "Pick the ticket that arrived first", "the one that has waited longest"]],
      tie: "Same arrival? Lower ticket ID first.",
      notes: "FIFO, first in first out. When an agent is free, look at the waiting tickets they can handle. If there "
        + "are none, wait for the next event. Otherwise give them the ticket that arrived first. Simple and fair by "
        + "arrival, but it ignores urgency." },
    { title: "Strict Priority: most urgent first", rule: "Always serve the most urgent ticket: Critical, then High, then Medium, then Low.",
      steps: [["FaExclamationTriangle", "Pick the most urgent ticket", "Critical > High > Medium > Low"]],
      tie: "Same urgency? Earliest arrival first.",
      notes: "Strict Priority always takes the most urgent waiting ticket. Among tickets of the same urgency, the "
        + "oldest goes first. Critical tickets are served fast, but on busy days Low tickets can wait for hours." },
    { title: "Priority with Aging: urgency plus waiting time", rule: "Urgent tickets go first, but every minute of waiting adds points, so old tickets rise.",
      steps: [["FaCalculator", "Score each ticket", "urgency points + 2 per minute waited"],
        ["FaTrophy", "Pick the highest score", "it goes first"]],
      tie: "Same score? More urgent, then older.",
      key: "Urgency points: Critical 1000 \u00b7 High 300 \u00b7 Medium 100 \u00b7 Low 0",
      notes: "Priority with Aging gives every waiting ticket a score: urgency points (Critical 1000, High 300, "
        + "Medium 100, Low 0) plus 2 points for every minute it has waited. The highest score goes first. Urgent "
        + "tickets still win, but a ticket that has waited long enough climbs to the top, so nobody waits forever." },
    { title: "SLA / Earliest Deadline First", rule: "Serve the ticket that is closest to missing its SLA target.",
      steps: [["FaCalendarAlt", "Work out each deadline", "arrival time + its SLA"],
        ["FaFlagCheckered", "Pick the earliest deadline", "closest to breaching"]],
      tie: "Same deadline? More urgent, then older.",
      key: "SLA targets: Critical 15 \u00b7 High 60 \u00b7 Medium 240 \u00b7 Low 480 min",
      notes: "Earliest Deadline First works out a deadline for each ticket: its arrival time plus the SLA for its "
        + "urgency, 15 minutes for Critical up to 480 for Low. It serves the earliest deadline first. On normal days "
        + "this matches Strict Priority; under pressure it rescues tickets that are about to miss their SLA." },
    { title: "Shortest Job First: quickest ticket first", rule: "Serve the ticket that takes the least time to solve.",
      steps: [["FaBolt", "Pick the shortest job", "fewest minutes of work"]],
      tie: "Same length? Earliest arrival first.",
      notes: "Shortest Job First picks the ticket with the shortest solving time, so the desk clears many tickets "
        + "quickly. It ignores urgency, so a long Critical ticket can wait behind quick easy ones. It also relies on "
        + "knowing the solving time in advance." },
  ];
  for (const f of flows) await slideAlgoFlow(f);
}

async function slideDemo() {
  pres.addSection({ title: "5. Demo" });
  const s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "5. Demo" });

  label(s, "DEMO", 0.8, 0.85, 6.5, "Demo label");
  s.addText([
    { text: "Live demo", options: { bold: true, breakLine: true } },
    { text: "Let\u2019s see it in action", options: { fontSize: 40, color: C.background2 } },
  ], { placeholder: "title" });
  s.addText("Switching to the NimbusDesk app", { placeholder: "body" });

  // Right: a big play button.
  s.addShape(pres.shapes.OVAL, { x: 8.9, y: 1.6, w: 2.6, h: 2.6, fill: { color: C.accent2 }, line: { type: "none" },
    objectName: "Play circle" });
  s.addImage({ data: await iconPng("FaPlay", PALETTE.colors.dk2), x: 9.85, y: 2.45, w: 0.9, h: 0.9,
    altText: "Play", objectName: "Play icon" });

  // Bottom: the three days we will run.
  label(s, "THE DAYS WE WILL RUN", 0.8, 5.55, 6.0, "Days label");
  [["Normal 1: steady day", C.accent3], ["Normal 2: with breaks", C.accent3], ["Edge: starvation flood", C.accent1]]
    .forEach(([t, fill], i) => {
      s.addText(t, { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.27, x: 0.8 + i * 3.4, y: 6.0, w: 3.15,
        h: 0.55, fill: { color: fill }, color: R.cardInk, bold: true, fontSize: 15, align: "center",
        valign: "middle", margin: 0, objectName: `Demo day ${i + 1}` });
    });

  s.addNotes("Switch to the app. Normal case 1, a steady day: load the Normal 1 preset, run FIFO and play the "
    + "animation for a few seconds, then run the comparison. FIFO scores 64.2 (D) and Criticals wait about 33 minutes "
    + "on average; Strict Priority and SLA/EDF score 93.1 (A) with Criticals waiting under 7 minutes. Normal case 2: "
    + "load Normal 2, where agents take breaks, and compare again: Priority with Aging wins with 94.2 and Shortest Job "
    + "First drops to 69.6. Edge case, the starvation flood: compare all five; Strict Priority leaves a Low ticket "
    + "waiting 304 minutes, Priority with Aging cuts that to 180 and scores best. Finally the Staffing tab on Normal 1: "
    + "Strict Priority and SLA/EDF need only 3 agents, FIFO needs 4, and the textbook Erlang C formula says 7.");
}

function slideResults() {
  pres.addSection({ title: "6. Results" });
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "6. Results" });
  s.addText("There is no holy grail algorithm", { placeholder: "title" });
  s.addText("Each algorithm wins on a different criterion. The best choice depends on what NimbusDesk needs.",
    { x: 0.8, y: 1.3, w: 11.73, h: 0.4, margin: 0, fontSize: 18, color: R.ink, isTextBox: true,
      objectName: "Subtitle" });

  // Numbers from the app's golden baselines (default settings).
  const cards = [
    { need: "Critical tickets answered fastest", pick: "Strict Priority or SLA / EDF",
      stat: "6.6 min", note: "average Critical wait on Normal 1 (FIFO: 33.2 min)" },
    { need: "No customer left waiting for hours", pick: "Priority with Aging",
      stat: "180 min", note: "longest Low wait on the starvation flood (Strict: 304)" },
    { need: "The shortest average wait", pick: "Shortest Job First",
      stat: "18.9 min", note: "lowest average wait of all five on Normal 1" },
    { need: "Nobody jumps the queue", pick: "FIFO",
      stat: "In order", note: "every ticket served by arrival time; the easiest rule to explain" },
  ];
  cards.forEach((c, i) => {
    const x = 0.8 + i * 2.99, y = 1.95, w = 2.75, ix = x + 0.25, iw = w - 0.5;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 3.95, rectRadius: 0.1,
      fill: { color: R.panel, transparency: R.panelTransparency }, line: { type: "none" }, objectName: `Need card ${i + 1}` });
    s.addText("IF YOU NEED", { x: ix, y: y + 0.25, w: iw, h: 0.3, margin: 0, fontSize: 12, bold: true,
      color: C.accent2, isTextBox: true, objectName: `Need label ${i + 1}` });
    s.addText(c.need, { x: ix, y: y + 0.55, w: iw, h: 0.85, margin: 0, fontSize: 18, bold: true, color: R.ink,
      valign: "top", isTextBox: true, objectName: `Need ${i + 1}` });
    s.addText("CHOOSE", { x: ix, y: y + 1.5, w: iw, h: 0.3, margin: 0, fontSize: 12, bold: true,
      color: C.accent2, isTextBox: true, objectName: `Choose label ${i + 1}` });
    s.addText(c.pick, { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.15, x: ix, y: y + 1.8, w: iw, h: 0.62,
      fill: { color: C.text2 }, color: C.background1, bold: true, fontSize: 14, align: "center", valign: "middle",
      margin: 0, objectName: `Pick ${i + 1}` });
    s.addText(c.stat, { x: ix, y: y + 2.6, w: iw, h: 0.5, margin: 0, fontSize: 26, bold: true,
      fontFace: THEME.headFontFace, color: R.ink, isTextBox: true, objectName: `Stat ${i + 1}` });
    s.addText(c.note, { x: ix, y: y + 3.1, w: iw, h: 0.7, margin: 0, fontSize: 12, color: C.accent4,
      valign: "top", isTextBox: true, objectName: `Stat note ${i + 1}` });
  });

  s.addText([
    { text: "OUR ANSWER   ", options: { bold: true, fontSize: 14, color: R.barLabel } },
    { text: "Set your priorities, run your own traffic, and let the framework pick the winner.",
      options: { fontSize: 18, color: R.barInk } },
  ], { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.12, x: 0.8, y: 6.15, w: 11.73, h: 0.58,
    fill: { color: R.bar }, valign: "middle", margin: [18, 18, 0, 0], objectName: "Our answer" });

  s.addNotes("The main lesson: there is no holy grail algorithm. Each one wins on a different criterion. If "
    + "NimbusDesk needs Critical tickets answered fastest, Strict Priority or Earliest Deadline First win: Criticals "
    + "wait 6.6 minutes on average on Normal 1, against 33 with FIFO. If no customer should wait for hours, Priority "
    + "with Aging wins: the longest Low wait on the starvation flood drops from 304 to 180 minutes. If the goal is "
    + "the shortest average wait, Shortest Job First wins with 18.9 minutes. And if nobody should ever jump the "
    + "queue, FIFO is the simplest and fairest by arrival. So the answer depends on NimbusDesk's priorities. Our "
    + "framework lets them set those priorities as weights, run their own traffic, and see which algorithm wins.");
}

async function slideAI() {
  pres.addSection({ title: "7. AI usage" });
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "7. AI usage" });
  s.addText("How we used AI", { placeholder: "title" });
  s.addText([
    { text: "Not vibe coding. ", options: { bold: true, color: C.accent1 } },
    { text: "We followed a proper AI software development life cycle using Claude Code." },
  ], { x: 0.8, y: 1.3, w: 11.73, h: 0.4, margin: 0, fontSize: 18, color: R.ink, isTextBox: true, objectName: "Subtitle" });

  // The lifecycle we followed.
  const steps = [["Requirements", "agreed in writing"], ["Design spec", "reviewed, approved"], ["Plan", "17 small tasks"],
    ["Build", "one task at a time"], ["Review", "after every task"], ["Test & ship", "181 tests pass"]];
  steps.forEach(([head, sub], i) => {
    const x = 0.8 + i * 1.996;
    s.addText([
      { text: `${i + 1}. ${head}`, options: { bold: true, fontSize: 14, color: C.background1, breakLine: true } },
      { text: sub, options: { fontSize: 12, color: C.background2 } },
    ], { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.12, x, y: 1.88, w: 1.75, h: 0.75,
      fill: { color: C.text2 }, align: "center", valign: "middle", margin: 0, objectName: `SDLC step ${i + 1}` });
    if (i < steps.length - 1) {
      s.addShape(pres.shapes.LINE, { x: x + 1.75, y: 2.255, w: 0.246, h: 0, objectName: `SDLC arrow ${i + 1}`,
        line: { color: C.accent4, width: 1.75, endArrowType: "triangle" } });
    }
  });

  const cols = [
    { icon: "FaRobot", head: "Where AI helped", items: [
      "Brainstorming the requirements and design", "Writing the engine, algorithms, app",
      "Tests, documentation and flowcharts", "Building this slide deck"] },
    { icon: "FaUsers", head: "What we decided", items: [
      "The problem framing and assumptions", "The service criteria and their weights",
      "Which data and test days to use", "Approving every step"] },
    { icon: "FaCheckCircle", head: "How we checked it", items: [
      "181 automated tests", "Golden baselines lock every score", "A review after every build step",
      "Every number on these slides checked in the app"] },
  ];
  for (let i = 0; i < cols.length; i++) {
    const c = cols[i], x = 0.8 + i * 4.015, y = 2.95, w = 3.7;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 3.0, rectRadius: 0.1,
      fill: { color: R.panel, transparency: R.panelTransparency }, line: { type: "none" }, objectName: `AI card ${i + 1}` });
    await iconCircle(s, c.icon, x + 0.3, y + 0.25, 0.5, R.iconHex, `AI card ${i + 1}`);
    s.addText(c.head, { x: x + 0.95, y: y + 0.25, w: w - 1.2, h: 0.5, margin: 0, fontSize: 18, bold: true,
      color: R.ink, valign: "middle", isTextBox: true, objectName: `AI card ${i + 1} heading` });
    s.addText(c.items.map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < c.items.length - 1 } })),
      { x: x + 0.3, y: y + 0.9, w: w - 0.5, h: 2.0, margin: 0, fontSize: 14, color: R.ink, paraSpaceAfter: 5,
        valign: "top", isTextBox: true, objectName: `AI card ${i + 1} items` });
  }

  s.addText("AI sped up the building. The decisions and the checking stayed with us.",
    { x: 0.8, y: 6.15, w: 11.73, h: 0.45, margin: 0, fontSize: 19, bold: true, color: R.ink, isTextBox: true,
      objectName: "AI takeaway" });

  s.addNotes("This was not vibe coding. We followed a proper AI software development life cycle: we agreed the "
    + "requirements in writing, wrote and approved a design spec, broke the work into a 17-task plan, built one "
    + "task at a time, reviewed every task, and shipped only when all 181 tests passed. "
    + "We used Claude, made by Anthropic, as a coding partner through Claude Code. It helped us brainstorm "
    + "the requirements and the design, wrote the simulation engine, the five algorithms and the app, wrote the "
    + "tests, documentation and flowcharts, and helped build this deck. We decided how to frame the problem and what "
    + "to assume, chose the service criteria and their weights, chose the data and test days, and reviewed and "
    + "approved every step. To check the work we rely on 181 automated tests, golden baselines that lock every "
    + "algorithm's score, a review after every build step, and we checked every number on these slides in the app.");
}

// --------------------------------------------------------------------------- build
(async () => {
  if (process.env.DECK_PART === "flowcharts") {
    // Standalone file with only the five algorithm flowcharts.
    pres.addSection({ title: "4. Algorithms" });
    await slideAlgoFlows();
  } else {
    slideTitle();
    await slideProblem();
    await slideAssumptions();
    slideDecomposition();
    await slideAlgorithms();
    await slideDemo();
    slideResults();
    await slideAI();
  }
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log(OUT);
})();
