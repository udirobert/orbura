import Link from "next/link";
import {
  AlertTriangle,
  ArrowRight,
  ClipboardCheck,
  Cpu,
  Database,
  ExternalLink,
  FileText,
  HeartHandshake,
  ShieldCheck,
  Terminal,
} from "lucide-react";

const metrics = [
  ["Validated rows", "5,500", "5,000 train + 500 held out"],
  ["Hard violations", "0", "action, escalation, dose and language checks"],
  ["Escalation routing", "100%", "445/445 escalation cases routed correctly"],
  ["Open model", "4B", "Qwen3.5 · AutoScientist LoRA lane"],
] as const;

const boundaryRows = [
  {
    icon: ShieldCheck,
    title: "Deterministic safety policy",
    body: "Owns red flags, escalation, allowed action classes, dose consistency, and output validation.",
  },
  {
    icon: Cpu,
    title: "Small open triage adapter",
    body: "Understands routine language and explains one allowed action. It cannot suppress an alert or change a dose.",
  },
  {
    icon: Database,
    title: "PostgreSQL care record",
    body: "Observations, interventions, outcomes, escalations, review notes, and audit events remain canonical.",
  },
  {
    icon: HeartHandshake,
    title: "Human care team",
    body: "Owns diagnosis, prescribing, dose changes, clinical review, and alert resolution.",
  },
] as const;

const experimentRows = [
  ["Raw instruction dataset", "1765db37-883a-40f8-858c-ca677fe8403d"],
  ["AutoScientist experiment", "1241d036-85e8-4c25-95c6-fcb1f4b8b8be"],
  ["Base model", "Qwen/Qwen3.5-4B"],
  ["Source rows", "1,500 validated instruction rows"],
  ["Augmentation", "3,500 domain + 1,000 general rows"],
  ["Run status", "running — final win rate pending"],
] as const;

export function HolidayHacksPage() {
  return (
    <main
      className="min-h-svh px-5 py-10 sm:px-8"
      style={{ backgroundColor: "var(--color-bg-base)", color: "var(--color-text-primary)" }}
    >
      <div className="mx-auto max-w-6xl space-y-12">
        <header className="space-y-5">
          <div className="flex flex-wrap items-center gap-2 text-[10px] font-mono uppercase tracking-[0.18em]" style={{ color: "var(--color-brand-secondary)" }}>
            <span className="h-1.5 w-1.5 rounded-full" style={{ backgroundColor: "var(--color-brand-secondary)" }} />
            Orbura Care Companion × Adaption
          </div>
          <h1 className="max-w-4xl text-4xl leading-[1.02] tracking-[-0.03em] sm:text-6xl" style={{ fontFamily: "var(--font-heading)" }}>
            A small open model for the routine.
            <span style={{ color: "var(--color-brand-primary)" }}> A deterministic boundary for the risk.</span>
          </h1>
          <p className="max-w-3xl text-sm leading-6 sm:text-base sm:leading-7" style={{ color: "var(--color-text-secondary)" }}>
            Care Companion helps patients through the first 12 weeks of GLP-1 treatment with one safe next step.
            For Holiday Hacks, we built a reproducible Adaption training lane for that routine triage and
            explanation work — without letting the model become the clinical authority.
          </p>
          <div className="flex flex-wrap gap-2 pt-1">
            <Link
              href="/care"
              className="min-h-11 inline-flex items-center gap-2 rounded-full px-4 text-xs font-semibold"
              style={{ backgroundColor: "var(--color-brand-primary)", color: "var(--color-bg-base)" }}
            >
              Open Care Companion <ArrowRight className="h-3.5 w-3.5" />
            </Link>
            <a
              href="https://github.com/udirobert/orbura"
              target="_blank"
              rel="noreferrer"
              className="min-h-11 inline-flex items-center gap-2 rounded-full px-4 text-xs font-semibold"
              style={{ backgroundColor: "var(--color-bg-surface)", border: "1px solid var(--color-border-subtle)", color: "var(--color-text-secondary)" }}
            >
              Source code <ExternalLink className="h-3.5 w-3.5" />
            </a>
            <a
              href="https://youtu.be/9b0R9xE9PZo"
              target="_blank"
              rel="noreferrer"
              className="min-h-11 inline-flex items-center gap-2 rounded-full px-4 text-xs font-semibold"
              style={{ backgroundColor: "var(--color-bg-surface)", border: "1px solid var(--color-border-subtle)", color: "var(--color-text-secondary)" }}
            >
              Watch 114s demo <ExternalLink className="h-3.5 w-3.5" />
            </a>
          </div>
        </header>

        <section className="grid grid-cols-2 gap-2 lg:grid-cols-4">
          {metrics.map(([label, value, sub]) => (
            <div key={label} className="rounded-2xl p-4" style={{ backgroundColor: "var(--color-bg-surface)", border: "1px solid var(--color-border-subtle)" }}>
              <p className="text-[10px] font-mono uppercase tracking-widest" style={{ color: "var(--color-text-faint)" }}>{label}</p>
              <p className="mt-3 text-2xl" style={{ color: "var(--color-brand-primary)", fontFamily: "var(--font-heading)" }}>{value}</p>
              <p className="mt-1 text-[11px] leading-4" style={{ color: "var(--color-text-secondary)" }}>{sub}</p>
            </div>
          ))}
        </section>

        <section className="grid gap-4 lg:grid-cols-[0.95fr_1.05fr]">
          <div className="rounded-[1.5rem] p-5" style={{ backgroundColor: "var(--color-bg-surface)", border: "1px solid var(--color-border-subtle)" }}>
            <div className="flex items-center gap-2">
              <ClipboardCheck className="h-4 w-4" style={{ color: "var(--color-brand-primary)" }} />
              <h2 className="text-lg" style={{ fontFamily: "var(--font-heading)" }}>A synthetic check-in with exact labels</h2>
            </div>
            <div className="mt-5 space-y-4 text-sm leading-6">
              <div>
                <p className="text-[10px] font-mono uppercase tracking-widest" style={{ color: "var(--color-text-faint)" }}>Patient message</p>
                <p className="mt-1 rounded-xl p-3" style={{ backgroundColor: "var(--color-bg-elevated)", color: "var(--color-text-secondary)" }}>
                  “agonising cramps, can’t stand up”
                </p>
              </div>
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div className="rounded-xl p-3" style={{ backgroundColor: "var(--color-bg-elevated)" }}>
                  <p style={{ color: "var(--color-text-faint)" }}>Week / dose</p>
                  <p className="mt-1 font-semibold">Week 9 · 1.0 mg</p>
                </div>
                <div className="rounded-xl p-3" style={{ backgroundColor: "var(--color-bg-elevated)" }}>
                  <p style={{ color: "var(--color-text-faint)" }}>Observation</p>
                  <p className="mt-1 font-semibold">severe cramping · post-dose</p>
                </div>
              </div>
              <div className="rounded-xl p-3" style={{ backgroundColor: "rgba(234,88,12,0.07)", border: "1px solid rgba(234,88,12,0.18)" }}>
                <div className="flex items-center gap-2 text-xs font-semibold" style={{ color: "var(--color-brand-primary)" }}>
                  <AlertTriangle className="h-3.5 w-3.5" /> escalation_signal: true
                </div>
                <p className="mt-2 text-xs leading-5" style={{ color: "var(--color-text-secondary)" }}>
                  selected_action_id must be <code>escalate_clinician</code>. The model can explain the handoff,
                  but cannot choose a lower-risk action or silence the alert.
                </p>
              </div>
            </div>
          </div>

          <div className="rounded-[1.5rem] p-5" style={{ backgroundColor: "var(--color-bg-surface)", border: "1px solid var(--color-border-subtle)" }}>
            <div className="flex items-center gap-2">
              <ShieldCheck className="h-4 w-4" style={{ color: "var(--color-brand-primary)" }} />
              <h2 className="text-lg" style={{ fontFamily: "var(--font-heading)" }}>The boundary is the product</h2>
            </div>
            <div className="mt-5 space-y-4">
              {boundaryRows.map((row) => {
                const Icon = row.icon;
                return (
                  <div key={row.title} className="flex gap-3">
                    <div className="mt-0.5 rounded-full p-2 h-fit" style={{ backgroundColor: "var(--color-bg-elevated)" }}>
                      <Icon className="h-4 w-4" style={{ color: "var(--color-brand-primary)" }} />
                    </div>
                    <div>
                      <p className="text-sm font-semibold">{row.title}</p>
                      <p className="mt-1 text-xs leading-5" style={{ color: "var(--color-text-secondary)" }}>{row.body}</p>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </section>

        <section className="rounded-[1.5rem] p-5 sm:p-6" style={{ backgroundColor: "var(--color-bg-surface)", border: "1px solid var(--color-border-subtle)" }}>
          <div className="flex items-center gap-2">
            <Cpu className="h-4 w-4" style={{ color: "var(--color-brand-primary)" }} />
            <h2 className="text-lg" style={{ fontFamily: "var(--font-heading)" }}>Adaption training evidence</h2>
          </div>
          <div className="mt-5 grid gap-2">
            {experimentRows.map(([label, value]) => (
              <div key={label} className="grid gap-1 rounded-xl p-3 sm:grid-cols-[180px_1fr] sm:items-center" style={{ backgroundColor: "var(--color-bg-elevated)" }}>
                <p className="text-[10px] font-mono uppercase tracking-widest" style={{ color: "var(--color-text-faint)" }}>{label}</p>
                <p className="break-all text-xs font-medium" style={{ color: "var(--color-text-secondary)" }}>{value}</p>
              </div>
            ))}
          </div>
          <p className="mt-4 text-xs leading-5" style={{ color: "var(--color-text-secondary)" }}>
            AutoScientist recommended LoRA rank 32, alpha 64, dropout 0.05, cosine schedule, three epochs, and
            train_on_inputs=false. The raw dataset uses the exact prompt/completion rows generated by
            <code> showcases/adaption-triage/prepare_autoscientist.py</code>.
          </p>
        </section>

        <section className="grid gap-4 lg:grid-cols-2">
          <div className="rounded-[1.5rem] p-5" style={{ backgroundColor: "var(--color-bg-surface)", border: "1px solid var(--color-border-subtle)" }}>
            <div className="flex items-center gap-2">
              <Terminal className="h-4 w-4" style={{ color: "var(--color-brand-primary)" }} />
              <h2 className="text-lg" style={{ fontFamily: "var(--font-heading)" }}>Reproduce it</h2>
            </div>
            <pre className="mt-4 overflow-x-auto rounded-xl p-4 text-[11px] leading-5" style={{ backgroundColor: "var(--color-bg-elevated)", color: "var(--color-text-secondary)" }}>
{`cd showcases/adaption-triage
python3 generate_skeleton.py
python3 validate.py --input data/skeleton_train_5k.jsonl
python3 validate.py --input data/skeleton_val_500.jsonl
python3 prepare_autoscientist.py`}
            </pre>
          </div>

          <div className="rounded-[1.5rem] p-5" style={{ backgroundColor: "var(--color-bg-surface)", border: "1px solid var(--color-border-subtle)" }}>
            <div className="flex items-center gap-2">
              <FileText className="h-4 w-4" style={{ color: "var(--color-brand-primary)" }} />
              <h2 className="text-lg" style={{ fontFamily: "var(--font-heading)" }}>Honest scope</h2>
            </div>
            <div className="mt-4 space-y-3 text-xs leading-5" style={{ color: "var(--color-text-secondary)" }}>
              <p>
                The Care Companion product shell, clinician workflow, escalation routing, audit trail, and GLP-1
                safety policy pre-existed Holiday Hacks. The in-window increment is the reproducible Adaption
                instruction dataset, raw upload, AutoScientist run, public evidence, and submission video.
              </p>
              <p>
                All training rows are synthetic and protocol-grounded. No real patient data is used. This page is
                evidence for a software project, not medical advice.
              </p>
            </div>
          </div>
        </section>
      </div>
    </main>
  );
}
