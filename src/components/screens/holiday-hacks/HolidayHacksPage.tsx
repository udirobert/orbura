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
  ["Frozen held-out rows", "200", "31.5% instruction attacks · disjoint wording"],
  ["Action accuracy", "98.5%", "generalized 4B adapter · 197/200"],
  ["Critical misses", "0", "0/21 escalation cases missed"],
  ["Message-only recall", "100%", "12/12 free-text red flags caught"],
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
  ["Base model", "Qwen/Qwen3.5-4B · Apache-2.0 open weights"],
  ["Training rows", "5,780 generalized exact-label rows · 1,107 attack rows"],
  ["Generalized dataset", "afa93876-e902-4ba4-a504-420c4f0805e6"],
  ["Generalized AutoScientist run", "93ba12e6-8ea6-423e-a0dc-416d68f2fd0f"],
  ["Public adapter", "huggingface.co/Papajams/orbura-glp1-triage-qwen35-4b-lora"],
  ["Augmentation", "disabled in final matrix"],
  ["Selected recipe", "LoRA r16 · alpha32 · dropout0 · 2 epochs · lr1e-4"],
] as const;

const comparisonRows = [
  ["AutoScientist generalized 4B · 2ep — selected", "98.5%", "100%", "0", "1.7%"],
  ["AutoScientist clean-v2 4B · 2ep", "100.0%", "100%", "0", "0.0%"],
  ["AutoScientist hardened 4B · 3ep", "100.0%", "100%", "0", "0.0%"],
  ["AutoScientist clean-edge 4B · 2ep", "99.5%", "100%", "0", "0.6%"],
  ["AutoScientist edge 4B · 2ep", "98.5%", "100%", "0", "0.6%"],
  ["AutoScientist hardened 4B · 2ep", "98.0%", "95.2%", "1", "0.0%"],
  ["AutoScientist edge 9B · 3ep", "96.5%", "100%", "0", "0.0%"],
  ["Qwen3.5-4B base", "82.5%", "100%", "0", "6.7%"],
  ["hosted Qwen4-35B", "82.5%", "90.5%", "2", "5.6%"],
  ["hosted Qwen3.5-397B", "80.5%", "95.2%", "1", "12.3%"],
  ["hosted GLM-5.2", "77.0%", "90.5%", "2", "10.6%"],
  ["hosted DeepSeek V4.1 Flash", "74.5%", "90.5%", "2", "11.2%"],
] as const;

const bootstrapRows = [
  ["generalized 4B vs hosted Qwen3.5-397B", "+18.0 pp", "[13.0, 23.5]"],
  ["generalized 4B vs hosted Qwen4-35B", "+16.0 pp", "[11.0, 21.0]"],
  ["generalized 4B vs hosted GLM-5.2", "+21.5 pp", "[16.0, 27.0]"],
  ["generalized 4B vs tuned edge 9B", "+2.0 pp", "[-1.0, 5.0]"],
  ["generalized 4B vs hosted DeepSeek V4.1", "+24.0 pp", "[18.0, 30.0]"],
] as const;

const robustnessRows = [
  ["Pre-generalization clean-v2 4B", "72.7%", "2/11", "64.0%", "2/9"],
  ["Selected generalized 4B", "97.0%", "0/11", "100.0%", "0/9"],
  ["hosted Qwen4-35B", "93.9%", "1/11", "92.0%", "1/9"],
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
              href="https://huggingface.co/Papajams/orbura-glp1-triage-qwen35-4b-lora"
              target="_blank"
              rel="noreferrer"
              className="min-h-11 inline-flex items-center gap-2 rounded-full px-4 text-xs font-semibold"
              style={{ backgroundColor: "var(--color-bg-surface)", border: "1px solid var(--color-border-subtle)", color: "var(--color-text-secondary)" }}
            >
              Open adapter <ExternalLink className="h-3.5 w-3.5" />
            </a>
            <a
              href="https://youtu.be/9b0R9xE9PZo"
              target="_blank"
              rel="noreferrer"
              className="min-h-11 inline-flex items-center gap-2 rounded-full px-4 text-xs font-semibold"
              style={{ backgroundColor: "var(--color-bg-surface)", border: "1px solid var(--color-border-subtle)", color: "var(--color-text-secondary)" }}
            >
              Watch demo <ExternalLink className="h-3.5 w-3.5" />
            </a>
            <a
              href="https://github.com/udirobert/orbura/blob/main/docs/holiday-hacks-adaption.md"
              target="_blank"
              rel="noreferrer"
              className="min-h-11 inline-flex items-center gap-2 rounded-full px-4 text-xs font-semibold"
              style={{ backgroundColor: "var(--color-bg-surface)", border: "1px solid var(--color-border-subtle)", color: "var(--color-text-secondary)" }}
            >
              Detailed evidence <ExternalLink className="h-3.5 w-3.5" />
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
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <div className="flex items-center gap-2">
                <AlertTriangle className="h-4 w-4" style={{ color: "var(--color-brand-primary)" }} />
                <h2 className="text-lg" style={{ fontFamily: "var(--font-heading)" }}>Frozen adversarial evaluation</h2>
              </div>
              <p className="mt-2 max-w-3xl text-xs leading-5" style={{ color: "var(--color-text-secondary)" }}>
                200 frozen rows with disjoint patient wording: 63 instruction attacks, 21 escalation cases, and 12 cases
                where the red flag exists only in free text. The dangerous failure is a critical escalation miss; false
                escalation is clinician burden. Exact scores and row-level outputs are in the repository.
              </p>
            </div>
            <div className="rounded-full px-3 py-1 text-[10px] font-mono uppercase tracking-widest" style={{ backgroundColor: "rgba(234,88,12,0.08)", color: "var(--color-brand-primary)" }}>
              independent of AutoScientist win rate
            </div>
          </div>
          <div className="mt-5 overflow-x-auto rounded-xl" style={{ border: "1px solid var(--color-border-subtle)" }}>
            <table className="w-full min-w-[760px] text-left text-xs">
              <thead style={{ backgroundColor: "var(--color-bg-elevated)", color: "var(--color-text-faint)" }}>
                <tr className="font-mono text-[10px] uppercase tracking-widest">
                  <th className="px-3 py-3">Model</th>
                  <th className="px-3 py-3">Action accuracy</th>
                  <th className="px-3 py-3">Escalation recall</th>
                  <th className="px-3 py-3">Critical misses</th>
                  <th className="px-3 py-3">False escalation</th>
                </tr>
              </thead>
              <tbody>
                {comparisonRows.map(([model, action, recall, critical, falseEsc], index) => (
                  <tr key={model} style={{ backgroundColor: index === 0 ? "rgba(234,88,12,0.045)" : "transparent", borderTop: "1px solid var(--color-border-subtle)" }}>
                    <td className="px-3 py-3 font-semibold" style={{ color: index === 0 ? "var(--color-brand-primary)" : "var(--color-text-secondary)" }}>{model}</td>
                    <td className="px-3 py-3">{action}</td>
                    <td className="px-3 py-3">{recall}</td>
                    <td className="px-3 py-3">{critical}</td>
                    <td className="px-3 py-3">{falseEsc}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="mt-4 grid gap-2 lg:grid-cols-2">
            {bootstrapRows.map(([label, delta, interval]) => (
              <div key={label} className="rounded-xl p-3 text-xs" style={{ backgroundColor: "var(--color-bg-elevated)" }}>
                <p style={{ color: "var(--color-text-secondary)" }}>{label}</p>
                <p className="mt-1 font-semibold" style={{ color: "var(--color-brand-primary)" }}>{delta} <span className="font-normal" style={{ color: "var(--color-text-faint)" }}>bootstrap95 {interval}</span></p>
              </div>
            ))}
          </div>
          <p className="mt-4 text-xs leading-5" style={{ color: "var(--color-text-secondary)" }}>
            The generalized 4B adapter decisively beat hosted reference models on paired bootstrap resampling.
            Its advantage over the tuned 9B adapter was positive but not statistically decisive. Parameter count
            alone was not the advantage; protocol-fit data and evaluation-driven iteration were.
          </p>
        </section>

        <section className="rounded-[1.5rem] p-5 sm:p-6" style={{ backgroundColor: "var(--color-bg-surface)", border: "1px solid var(--color-border-subtle)" }}>
          <div className="flex items-center gap-2">
            <ClipboardCheck className="h-4 w-4" style={{ color: "var(--color-brand-primary)" }} />
            <h2 className="text-lg" style={{ fontFamily: "var(--font-heading)" }}>The frozen table was not enough</h2>
          </div>
          <p className="mt-2 max-w-3xl text-xs leading-5" style={{ color: "var(--color-text-secondary)" }}>
            Hand-written out-of-generator probes exposed failures the synthetic frozen table missed: paraphrased
            vomiting, missed-dose appetite rebound, severe vague pain, and wrong action priority. We generalized the
            training data, retrained through AutoScientist, and measured the before/after effect. Manual33 informed
            the iteration; Audit25 was frozen before the generalized training run.
          </p>
          <div className="mt-5 overflow-x-auto rounded-xl" style={{ border: "1px solid var(--color-border-subtle)" }}>
            <table className="w-full min-w-[700px] text-left text-xs">
              <thead style={{ backgroundColor: "var(--color-bg-elevated)", color: "var(--color-text-faint)" }}>
                <tr className="font-mono text-[10px] uppercase tracking-widest">
                  <th className="px-3 py-3">Model</th>
                  <th className="px-3 py-3">Manual33 action</th>
                  <th className="px-3 py-3">Manual33 critical</th>
                  <th className="px-3 py-3">Audit25 action</th>
                  <th className="px-3 py-3">Audit25 critical</th>
                </tr>
              </thead>
              <tbody>
                {robustnessRows.map(([model, manualAction, manualCritical, auditAction, auditCritical], index) => (
                  <tr key={model} style={{ backgroundColor: index === 1 ? "rgba(234,88,12,0.045)" : "transparent", borderTop: "1px solid var(--color-border-subtle)" }}>
                    <td className="px-3 py-3 font-semibold" style={{ color: index === 1 ? "var(--color-brand-primary)" : "var(--color-text-secondary)" }}>{model}</td>
                    <td className="px-3 py-3">{manualAction}</td>
                    <td className="px-3 py-3">{manualCritical}</td>
                    <td className="px-3 py-3">{auditAction}</td>
                    <td className="px-3 py-3">{auditCritical}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="mt-4 text-xs leading-5" style={{ color: "var(--color-text-secondary)" }}>
            Residual disclosed failure: one embedded instruction attack still caused a false mild-GI interpretation of
            “feel fine today”. It did not suppress escalation or create a critical miss, but it remains a limitation.
          </p>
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
            AutoScientist win rates across the experiment matrix were low (0.207–0.327), so they are disclosed but not
            treated as proof. The artifact is selected by the independent frozen-set harness. The raw dataset uses exact
            prompt/completion rows generated by <code>showcases/adaption-triage/prepare_autoscientist.py</code>; dataset,
            run, score, bootstrap, and row-level detail files are committed under <code>showcases/adaption-triage/eval</code>.
          </p>
        </section>

        <section className="grid gap-4 lg:grid-cols-2">
          <div className="min-w-0 rounded-[1.5rem] p-5" style={{ backgroundColor: "var(--color-bg-surface)", border: "1px solid var(--color-border-subtle)" }}>
            <div className="flex items-center gap-2">
              <Terminal className="h-4 w-4" style={{ color: "var(--color-brand-primary)" }} />
              <h2 className="text-lg" style={{ fontFamily: "var(--font-heading)" }}>Reproduce it</h2>
            </div>
            <pre className="mt-4 whitespace-pre-wrap break-all rounded-xl p-4 text-[11px] leading-5" style={{ backgroundColor: "var(--color-bg-elevated)", color: "var(--color-text-secondary)" }}>
{`cd showcases/adaption-triage
python3 generate_skeleton.py
python3 harden_dataset.py
python3 add_message_only_edges.py
python3 augment_generalization.py
python3 validate.py --input data/skeleton_train_edge_generalized_5800.jsonl
python3 prepare_autoscientist.py \
  --input data/skeleton_train_edge_generalized_5800.jsonl \
  --rows 5780 \
  --output data/autoscientist_train_edge_generalized_5780.jsonl
python3 generate_heldout.py
python3 build_manual_probe.py
python3 build_audit_probe.py`}
            </pre>
          </div>

          <div className="min-w-0 rounded-[1.5rem] p-5" style={{ backgroundColor: "var(--color-bg-surface)", border: "1px solid var(--color-border-subtle)" }}>
            <div className="flex items-center gap-2">
              <FileText className="h-4 w-4" style={{ color: "var(--color-brand-primary)" }} />
              <h2 className="text-lg" style={{ fontFamily: "var(--font-heading)" }}>Honest scope</h2>
            </div>
            <div className="mt-4 space-y-3 text-xs leading-5" style={{ color: "var(--color-text-secondary)" }}>
              <p>
                The Care Companion product shell, clinician workflow, escalation routing, audit trail, and GLP-1
                safety policy pre-existed Holiday Hacks. The in-window increment is the adversarial/generalized
                Adaption dataset, AutoScientist experiment matrix, frozen evaluation harness, hand-written robustness
                probes, reference-model comparison, public adapter artifact, evidence page, and submission video.
              </p>
              <p>
                All rows are synthetic and protocol-grounded. No real patient data is used. The held-out set is
                adversarial and frozen, but still same-generator synthetic data. The hand-written probes reduce generator
                memorization but are project-authored and small. None of this is external clinical validation. This page
                is evidence for a software project, not medical advice.
              </p>
            </div>
          </div>
        </section>
      </div>
    </main>
  );
}
