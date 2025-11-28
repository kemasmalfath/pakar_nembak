// app/api/diagnose/route.js
import { NextResponse } from "next/server";
import { spawnSync } from "child_process";
import path from "path";

export async function POST(req) {
  try {
    const body = await req.json();
    const budget = Number(body.budget || 0);
    const needs = body.needs || "harian";
    const gaming_duration = Number(body.gaming_duration || 0);
    const need_duration_years = Number(body.need_duration_years || 1);

    // Path ke script python (relatif dari project root)
    const scriptPath = path.join(process.cwd(), "python", "engine.py");

    // Kirim data ke python via stdin JSON supaya aman
    const inputJson = JSON.stringify({ budget, needs, gaming_duration, need_duration_years });

    // Use "py" command for Python on Windows
    const py = spawnSync("py", [scriptPath], {
      input: inputJson,
      encoding: "utf-8",
      timeout: 10000,
    });

    if (py.error) {
      console.error("Spawn error:", py.error);
      return NextResponse.json({ error: "Failed to run python script", detail: String(py.error) }, { status: 500 });
    }

    if (py.status !== 0) {
      console.error("Python stderr:", py.stderr);
      console.error("Python exit code:", py.status);
      console.error("Python stdout:", py.stdout);
      const stderr = py.stderr || `python exit with non-zero status: ${py.status}`;
      return NextResponse.json({ error: "Python error", detail: stderr }, { status: 500 });
    }

    const out = py.stdout;
    let parsed;
    try {
      parsed = JSON.parse(out);
    } catch (e) {
      console.error("JSON parse error:", e, "stdout:", out);
      return NextResponse.json({ error: "Invalid JSON from python", stdout: out }, { status: 500 });
    }

    return NextResponse.json(parsed);
  } catch (err) {
    console.error(err);
    return NextResponse.json({ error: err.message || "Unknown error" }, { status: 500 });
  }
}
