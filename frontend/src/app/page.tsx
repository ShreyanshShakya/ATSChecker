"use client";

import { useMemo, useState } from "react";
import type { ChangeEvent, CSSProperties, DragEvent } from "react";
import {
  AlertCircle, ArrowRight, BadgeCheck, Check, CircleHelp, Download, FileText, Info,
  LayoutDashboard, RefreshCw, ScanSearch, ShieldCheck, Sparkles, Trash2, UploadCloud,
} from "lucide-react";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000/api/v1";

type ParsedSection = { name: string; text: string };
type ParseResult = {
  document_id: string;
  file_type: string;
  extracted_text: string;
  sections: ParsedSection[];
  page_count?: number | null;
  diagnostics: { code: string; severity: string; message: string }[];
};
type Requirement = { text: string; category: string; importance: string; source_excerpt: string; match_terms?: string[] };
type Match = {
  requirement: Requirement;
  status: string;
  match_type: string;
  evidence: { section: string; text: string }[];
  explanation: string;
};
type Analysis = {
  requirements: Requirement[];
  matches: Match[];
  alignment: {
    score: number | null;
    formula: string;
    matched_weight: number;
    total_weight: number;
    excluded_for_review: number;
    reason?: string | null;
  };
  readability: {
    score: number;
    grade: string;
    formula: string;
    penalty_points: number;
    findings: { code: string; severity: string; message: string }[];
  };
  content_quality: {
    bullets_analyzed: number;
    quantified_bullets: number;
    quantified_bullet_ratio: number | null;
    weak_bullets: { text: string; issue: string }[];
    findings: string[];
  };
  readability_findings: string[];
  limitations: string[];
};

function humanize(value: string) {
  return value.replaceAll("_", " ").replace(/^./, (letter) => letter.toUpperCase());
}

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [jobDescription, setJobDescription] = useState("");
  const [dragging, setDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [parsed, setParsed] = useState<ParseResult | null>(null);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);

  const matchedCount = useMemo(
    () => analysis?.matches.filter((item) => item.status === "matched").length ?? 0,
    [analysis],
  );
  const missingCount = useMemo(
    () => analysis?.matches.filter((item) => item.status === "not_found_in_resume").length ?? 0,
    [analysis],
  );

  function chooseFile(nextFile?: File) {
    if (!nextFile) return;
    const extension = nextFile.name.split(".").pop()?.toLowerCase();
    if (!["pdf", "docx"].includes(extension || "")) {
      setError("Please choose a PDF or DOCX resume.");
      return;
    }
    if (nextFile.size > 8 * 1024 * 1024) {
      setError("The current upload limit is 8 MB.");
      return;
    }
    setError("");
    setFile(nextFile);
    setParsed(null);
    setAnalysis(null);
  }

  function onFileChange(event: ChangeEvent<HTMLInputElement>) {
    chooseFile(event.target.files?.[0]);
    event.target.value = "";
  }

  function onDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setDragging(false);
    chooseFile(event.dataTransfer.files?.[0]);
  }

  async function runAnalysis() {
    if (!file) {
      setError("Upload your resume before starting the analysis.");
      return;
    }
    if (jobDescription.trim().length < 30) {
      setError("Add a job description with at least 30 characters.");
      return;
    }

    setLoading(true);
    setError("");
    setAnalysis(null);
    try {
      const form = new FormData();
      form.append("file", file);
      const parseResponse = await fetch(`${API_BASE}/resumes/parse`, {
        method: "POST",
        body: form,
      });
      if (!parseResponse.ok) {
        const body = await parseResponse.json().catch(() => null);
        throw new Error(body?.detail || `Resume parsing failed (${parseResponse.status}).`);
      }
      const parseData = (await parseResponse.json()) as ParseResult;
      setParsed(parseData);

      const sections = Object.fromEntries(
        parseData.sections.map((section) => [section.name, section.text]),
      );
      const analysisResponse = await fetch(`${API_BASE}/analyses`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          resume: {
            extracted_text: parseData.extracted_text,
            sections,
            file_type: parseData.file_type,
            page_count: parseData.page_count,
            document_diagnostics: parseData.diagnostics,
          },
          job_description: jobDescription,
        }),
      });
      if (!analysisResponse.ok) {
        const body = await analysisResponse.json().catch(() => null);
        throw new Error(body?.detail || `Analysis failed (${analysisResponse.status}).`);
      }
      setAnalysis((await analysisResponse.json()) as Analysis);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  function exportAnalysis() {
    if (!analysis) return;
    const report = {
      generated_at: new Date().toISOString(),
      resume_file_name: file?.name ?? null,
      job_description: jobDescription,
      analysis,
    };
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "atschecker-analysis.json";
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  function reset() {
    setFile(null);
    setParsed(null);
    setAnalysis(null);
    setJobDescription("");
    setError("");
  }

  const score = analysis ? analysis.alignment.score : null;

  return (
    <div className="shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark"><ScanSearch size={19} /></div>
          <div>ATSChecker<small>Resume intelligence</small></div>
        </div>
        <div className="top-meta"><span className="status-dot" /> Local analysis engine <span>·</span> v0.1</div>
      </header>

      <main className="page">
        <section className="hero">
          <div>
            <div className="eyebrow"><Sparkles size={13} /> Resume intelligence workspace</div>
            <h1>Make every application<br />count.</h1>
            <p>Understand how clearly your resume communicates your experience against a real job description. Get transparent matching results, parsing diagnostics, and evidence-backed next steps.</p>
          </div>
          <div className="hero-note"><ShieldCheck size={16} /> Your resume is processed for this analysis only</div>
        </section>

        <div className="layout">
          <section className="card">
            <div className="card-head">
              <div><h2 className="card-title">Start an analysis</h2><p className="card-subtitle">Add your resume and the job you want to target.</p></div>
              <span className="step">01 / 02</span>
            </div>
            <div className="card-body">
              {!file ? (
                <div
                  className={`dropzone ${dragging ? "dragging" : ""}`}
                  onDragOver={(event) => { event.preventDefault(); setDragging(true); }}
                  onDragLeave={() => setDragging(false)}
                  onDrop={onDrop}
                >
                  <div>
                    <div className="upload-icon"><UploadCloud size={22} /></div>
                    <h3>Drop your resume here</h3>
                    <p>PDF or DOCX · Maximum 8 MB<br />Text-based documents work best</p>
                    <label className="file-button">
                      Browse files
                      <input type="file" accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document" onChange={onFileChange} hidden />
                    </label>
                  </div>
                </div>
              ) : (
                <div className="file-chip">
                  <div className="file-icon"><FileText size={19} /></div>
                  <div className="file-info"><strong>{file.name}</strong><span>{(file.size / 1024).toFixed(0)} KB · Ready to parse</span></div>
                  <button aria-label="Remove resume" onClick={() => { setFile(null); setParsed(null); setAnalysis(null); }} style={{ border: 0, background: "transparent", color: "#829087" }}><Trash2 size={16} /></button>
                </div>
              )}

              <div className="text-label">Job description <span>{jobDescription.length.toLocaleString()} characters</span></div>
              <textarea
                value={jobDescription}
                onChange={(event) => setJobDescription(event.target.value)}
                placeholder="Paste the complete job description here. Include responsibilities, required skills, preferred qualifications, and experience expectations for a more useful comparison."
              />
              <button className="primary-button" disabled={loading || !file || jobDescription.trim().length < 30} onClick={runAnalysis}>
                {loading ? <><span className="spinner" /> Analysing your resume…</> : <>Analyse resume <ArrowRight size={15} /></>}
              </button>
              <p className="helper">Your document is not saved. The first version uses deterministic extraction and matching.</p>
              {error && <div className="alert error"><AlertCircle size={15} />{error}</div>}
            </div>
          </section>

          <div className="right-stack">
            {!analysis ? (
              <section className="card empty-state">
                <div className="empty-illustration"><LayoutDashboard size={31} /></div>
                <h2>Your analysis will appear here</h2>
                <p>Upload a resume and paste a job description to see your job alignment estimate, matched requirements, and document diagnostics.</p>
              </section>
            ) : (
              <>
                <section className="card">
                  <div className="result-top">
                    <div className="score-ring" style={{ "--score": `${score ?? 0}%` } as CSSProperties}>
                      <div className="score-inner"><strong>{score === null ? "—" : Math.round(score)}</strong><span>Match estimate</span></div>
                    </div>
                    <div className="result-copy">
                      <div className="eyebrow"><BadgeCheck size={13} /> Analysis complete</div>
                      <h2>{score === null ? "Not enough signal yet" : score >= 75 ? "Strong requirement coverage" : score >= 50 ? "Some requirements aligned" : "Room to strengthen alignment"}</h2>
                      <p>{analysis.alignment.reason || "This estimate reflects evidence-backed matches across the skills detected in this job description. Review the requirement-level details below."}</p>
                    </div>
                  </div>
                  <div className="mini-stats">
                    <div className="stat"><strong>{matchedCount}</strong><span>Matched</span></div>
                    <div className="stat"><strong>{missingCount}</strong><span>Not found in resume</span></div>
                    <div className="stat"><strong>{analysis.requirements.length}</strong><span>Detected requirements</span></div>\n                    <div className="stat"><strong>{analysis.readability.score}/100</strong><span>Document readability · {analysis.readability.grade}</span></div>
                  </div>
                </section>

                <section className="card">
                  <div className="section-heading"><h3>Requirement matching</h3><span>{analysis.matches.length} checked</span></div>
                  <div className="match-list">
                    {analysis.matches.length === 0 ? (
                      <div className="finding"><CircleHelp size={14} /> No supported skills were detected in this job description. Try including the complete requirements section.</div>
                    ) : analysis.matches.map((item, index) => (
                      <div className="match-row" key={`${item.requirement.text}-${index}`}>
                        <div className="match-main">
                          <strong>{item.requirement.text}</strong>
                          <p>{item.requirement.importance} · {item.explanation}</p>
                          {item.requirement.match_terms?.length ? <p>Examples named in the job description: {item.requirement.match_terms.join(", ")}</p> : null}
                          {item.evidence[0] && <p><b>Evidence · {item.evidence[0].section}:</b> “{item.evidence[0].text}”</p>}
                        </div>
                        <span className={`badge ${item.status}`}>{humanize(item.status)}</span>
                      </div>
                    ))}
                  </div>
                </section>

                <section className="card">
                  <div className="section-heading"><h3>Resume content quality</h3><span>Writing signals, not a truth score</span></div>
                  <div className="mini-stats">
                    <div className="stat"><strong>{analysis.content_quality.bullets_analyzed}</strong><span>Achievement-style bullets</span></div>
                    <div className="stat"><strong>{analysis.content_quality.quantified_bullets}</strong><span>With metric evidence · {analysis.content_quality.quantified_bullet_ratio === null ? "n/a" : `${analysis.content_quality.quantified_bullet_ratio}%`}</span></div>
                  </div>
                  <div className="findings">
                    {analysis.content_quality.findings.map((item, index) => <div className="finding" key={index}><Check size={14} />{item}</div>)}
                  </div>
                  {analysis.content_quality.weak_bullets.length > 0 && <div className="match-list">
                    {analysis.content_quality.weak_bullets.map((item, index) => (
                      <div className="match-row" key={index}>
                        <div className="match-main"><strong>Review this bullet</strong><p>“{item.text}”</p><p>{item.issue}</p></div>
                      </div>
                    ))}
                  </div>}
                </section>

                <section className="card">
                  <div className="section-heading"><h3>Document diagnostics</h3><span>{parsed?.diagnostics.length ?? 0} parser warnings</span></div>
                  <div className="findings">
                    {parsed?.diagnostics.map((item, index) => <div className="finding" key={index}><Info size={14} />{item.message}</div>)}
                    {analysis.readability_findings.map((item, index) => <div className="finding" key={`f-${index}`}><Check size={14} />{item}</div>)}
                    <div className="finding"><FileText size={14} />{parsed?.sections.length ?? 0} standard resume sections identified · {parsed?.page_count ? `${parsed.page_count} PDF pages` : "DOCX document"}</div>
                  </div>
                </section>

                <details className="extract-preview">
                  <summary>Review extracted resume text</summary>
                  <pre>{parsed?.extracted_text || "No text was extracted."}</pre>
                </details>

<div className="result-actions">
                  <button className="primary-button export-button" onClick={exportAnalysis}>
                    <Download size={14} /> Download JSON report
                  </button>
                  <button className="primary-button reset-button" onClick={reset}>
                    <RefreshCw size={14} /> Start a new analysis
                  </button>
                </div>
              </>
            )}
          </div>
        </div>

        <div className="disclaimer"><Info size={15} /> <div><b>Important:</b> ATSChecker provides an independent heuristic assessment, not a score from an employer’s ATS. A missing resume keyword does not mean you lack that skill, and no score can guarantee a hiring outcome. Always verify that suggested resume changes accurately represent your experience.</div></div>
        <div className="footer">ATSChecker · Evidence before scores · Your document is processed for this analysis only</div>
      </main>
    </div>
  );
}
