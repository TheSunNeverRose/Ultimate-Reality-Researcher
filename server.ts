import express from "express";
import path from "path";
import { exec, spawn } from "child_process";
import fs from "fs";
import { createServer as createViteServer } from "vite";

const app = express();
const PORT = 3000;

app.use(express.json());

// Background worker state
let isAutoRunning = false;
let autoWorkerProcess: any = null;

// Helper to run Python command synchronously or via promise
function runPythonCommand(args: string[]): Promise<string> {
  return new Promise((resolve, reject) => {
    const pythonExecutable = process.platform === "win32" ? "python" : "python3";
    exec(`${pythonExecutable} ${args.join(" ")}`, { cwd: process.cwd() }, (error, stdout, stderr) => {
      if (error) {
        // Try fallback to 'python' if python3 fails or vice versa
        exec(`python ${args.join(" ")}`, { cwd: process.cwd() }, (err2, stdout2) => {
          if (err2) {
            resolve(stdout || stderr || err2.message);
          } else {
            resolve(stdout2);
          }
        });
      } else {
        resolve(stdout);
      }
    });
  });
}

// REST API Endpoints

// 1. Get Status
app.get("/api/status", async (req, res) => {
  try {
    const pyOutput = await runPythonCommand([
      "-c",
      "import json; from memory import ResearchMemory; m = ResearchMemory(); state = m.get_session_state(); summary = m.get_questions_summary(); print(json.dumps({'state': state, 'summary': summary}))"
    ]);
    const jsonStart = pyOutput.indexOf("{");
    if (jsonStart !== -1) {
      const parsed = JSON.parse(pyOutput.substring(jsonStart));
      return res.json({ success: true, state: parsed.state, summary: parsed.summary, isAutoRunning });
    }
  } catch (err) {
    console.error("Status endpoint error:", err);
  }
  return res.json({
    success: true,
    state: {
      cycle_count: 0,
      current_stage: "STAGE_1_EXISTENCE",
      current_question: "Why does anything exist rather than absolute nothingness?",
      current_conclusion: "System initialized. Ready for research curriculum.",
      confidence: "UNDETERMINED"
    },
    summary: {
      total_questions: 48,
      explored_questions: 0,
      unexplored_questions: 48,
      resolved_questions: 0,
      contested_questions: 0
    },
    isAutoRunning
  });
});

// 2. Run Single Cycle
app.post("/api/cycle/run", async (req, res) => {
  try {
    const output = await runPythonCommand(["main.py", "--once"]);
    return res.json({ success: true, output });
  } catch (err: any) {
    return res.status(500).json({ success: false, error: err.message });
  }
});

// 2b. Run Current Stage (All Remaining Questions in Stage)
app.post("/api/stage/run", async (req, res) => {
  try {
    const output = await runPythonCommand(["main.py", "--stage"]);
    return res.json({ success: true, output });
  } catch (err: any) {
    return res.status(500).json({ success: false, error: err.message });
  }
});

// 3. Toggle Auto Research Loop / Full Curriculum Execution
app.post("/api/cycle/auto", (req, res) => {
  const { action, mode } = req.body; // action: "start" | "stop", mode: "curriculum" | "continuous"
  if (action === "start") {
    if (!isAutoRunning) {
      isAutoRunning = true;
      const pythonExecutable = process.platform === "win32" ? "python" : "python3";
      const cmdArgs = mode === "curriculum" ? ["main.py", "--all"] : ["main.py"];
      autoWorkerProcess = spawn(pythonExecutable, cmdArgs, { cwd: process.cwd() });
      autoWorkerProcess.stdout.on("data", (data: any) => console.log(`[Python Worker]: ${data}`));
      autoWorkerProcess.stderr.on("data", (data: any) => console.error(`[Python Worker Err]: ${data}`));
      autoWorkerProcess.on("close", () => { isAutoRunning = false; });
    }
  } else {
    if (autoWorkerProcess) {
      autoWorkerProcess.kill("SIGINT");
      autoWorkerProcess = null;
    }
    isAutoRunning = false;
  }
  return res.json({ success: true, isAutoRunning });
});

// 3b. Reset Database
app.post("/api/reset", async (req, res) => {
  try {
    if (autoWorkerProcess) {
      autoWorkerProcess.kill("SIGINT");
      autoWorkerProcess = null;
      isAutoRunning = false;
    }
    await runPythonCommand(["main.py", "--reset"]);
    return res.json({ success: true, message: "Database reset to initial 12-stage curriculum." });
  } catch (err: any) {
    return res.status(500).json({ success: false, error: err.message });
  }
});

// 3c. Get All Tracked Questions across All 12 Stages
app.get("/api/questions", async (req, res) => {
  try {
    const pyOutput = await runPythonCommand([
      "-c",
      "import json; from memory import ResearchMemory; m = ResearchMemory(); print(json.dumps(m.get_all_questions()))"
    ]);
    const jsonStart = pyOutput.indexOf("[");
    if (jsonStart !== -1) {
      const questions = JSON.parse(pyOutput.substring(jsonStart));
      return res.json({ success: true, questions });
    }
  } catch (err) {
    console.error("Questions error:", err);
  }
  return res.json({ success: true, questions: [] });
});

// 4. Get Cycles History
app.get("/api/cycles", async (req, res) => {
  try {
    const pyOutput = await runPythonCommand([
      "-c",
      "import json; from memory import ResearchMemory; m = ResearchMemory(); print(json.dumps(m.get_all_cycles(30)))"
    ]);
    const jsonStart = pyOutput.indexOf("[");
    if (jsonStart !== -1) {
      const cycles = JSON.parse(pyOutput.substring(jsonStart));
      return res.json({ success: true, cycles });
    }
  } catch (err) {
    console.error("Cycles error:", err);
  }
  return res.json({ success: true, cycles: [] });
});

// 5. Get Evidence Ledger
app.get("/api/evidence", async (req, res) => {
  try {
    const pyOutput = await runPythonCommand([
      "-c",
      "import json; from memory import ResearchMemory; m = ResearchMemory(); print(json.dumps(m.get_recent_evidence(30)))"
    ]);
    const jsonStart = pyOutput.indexOf("[");
    if (jsonStart !== -1) {
      const evidence = JSON.parse(pyOutput.substring(jsonStart));
      return res.json({ success: true, evidence });
    }
  } catch (err) {
    console.error("Evidence error:", err);
  }
  return res.json({ success: true, evidence: [] });
});

// 6. Get Propositions Chain (P1-P8)
app.get("/api/propositions", async (req, res) => {
  try {
    const pyOutput = await runPythonCommand([
      "-c",
      "import json; from memory import ResearchMemory; m = ResearchMemory(); print(json.dumps(m.get_propositions()))"
    ]);
    const jsonStart = pyOutput.indexOf("[");
    if (jsonStart !== -1) {
      const propositions = JSON.parse(pyOutput.substring(jsonStart));
      return res.json({ success: true, propositions });
    }
  } catch (err) {
    console.error("Propositions error:", err);
  }
  return res.json({ success: true, propositions: [] });
});

// 7. Get Worldviews Matrix
app.get("/api/worldviews", async (req, res) => {
  try {
    const pyOutput = await runPythonCommand([
      "-c",
      "import json; from memory import ResearchMemory; m = ResearchMemory(); print(json.dumps(m.get_worldviews()))"
    ]);
    const jsonStart = pyOutput.indexOf("[");
    if (jsonStart !== -1) {
      const worldviews = JSON.parse(pyOutput.substring(jsonStart));
      return res.json({ success: true, worldviews });
    }
  } catch (err) {
    console.error("Worldviews error:", err);
  }
  return res.json({ success: true, worldviews: [] });
});

// 8. Get Debates History & Transcripts
app.get("/api/debates", async (req, res) => {
  try {
    const pyOutput = await runPythonCommand([
      "-c",
      "import json; from memory import ResearchMemory; m = ResearchMemory(); print(json.dumps(m.get_debates(30)))"
    ]);
    const jsonStart = pyOutput.indexOf("[");
    if (jsonStart !== -1) {
      const debates = JSON.parse(pyOutput.substring(jsonStart));
      return res.json({ success: true, debates });
    }
  } catch (err) {
    console.error("Debates error:", err);
  }
  return res.json({ success: true, debates: [] });
});

// 9. Get Debate Metrics (Adjudicator, Evidence vs AI agreement)
app.get("/api/debates/metrics", async (req, res) => {
  try {
    const pyOutput = await runPythonCommand([
      "-c",
      "import json; from memory import ResearchMemory; m = ResearchMemory(); print(json.dumps(m.get_debate_metrics()))"
    ]);
    const jsonStart = pyOutput.indexOf("{");
    if (jsonStart !== -1) {
      const metrics = JSON.parse(pyOutput.substring(jsonStart));
      return res.json({ success: true, metrics });
    }
  } catch (err) {
    console.error("Debate metrics error:", err);
  }
  return res.json({ success: true, metrics: { total_debates: 0, avg_rounds: 0, avg_adjudicator_score: 0, avg_evidence_agreement: 0, avg_ai_agreement: 0, total_sources_audited: 0 } });
});

// 10. Generate & Get Report
app.get("/api/report", async (req, res) => {
  try {
    await runPythonCommand(["main.py", "--report"]);
    const reportPath = path.join(process.cwd(), "reports", "LATEST_REPORT.md");
    if (fs.existsSync(reportPath)) {
      const reportMd = fs.readFileSync(reportPath, "utf-8");
      return res.json({ success: true, report: reportMd });
    }
  } catch (err) {
    console.error("Report error:", err);
  }
  return res.json({ success: false, error: "Report generation failed." });
});

async function startServer() {
  if (process.env.NODE_ENV !== "production") {
    const vite = await createViteServer({
      server: { middlewareMode: true },
      appType: "spa",
    });
    app.use(vite.middlewares);
  } else {
    const distPath = path.join(process.cwd(), "dist");
    app.use(express.static(distPath));
    app.get("*", (req, res) => {
      res.sendFile(path.join(distPath, "index.html"));
    });
  }

  app.listen(PORT, "0.0.0.0", () => {
    console.log(`Ultimate Reality Researcher Server running on http://0.0.0.0:${PORT}`);
  });
}

startServer();
