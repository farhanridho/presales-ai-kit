---
inclusion: auto
name: ai-platform-best-practices
description: Best practices for AI platform and use case work: use case scoring, LangGraph, A2A, MCP, pilot to production phases, failure modes. Use when scoping, scoring or designing an AI or agentic use case.
---

# AI Platform & Use Case Development — Best Practices Reference

> Dikompilasi 2026-11-24 dari riset: Stanford Enterprise AI Playbook (51 cases), McKinsey AI reports,
> Datadog 2026 State of AI Engineering, IBM AI ROI Dataset (200 B2B deployments), Google A2A Protocol docs,
> Altimetrik (35+ implementations), dan multiple 2025–2026 production case studies.
> Konteks: Farhan Ridho (ICS Compute) — AI consulting & agentic platform development.

---

## 0. The Core Truth (dari 51 enterprise cases — Stanford)

> *"Across 51 enterprise cases, the difference was never the AI model. It was always the organization."*
> — Stanford Digital Economy Lab, 2026

**Angka kunci:**
- 70–95% AI initiatives gagal mencapai expected outcomes (RAND, MIT)
- Hanya 5% enterprises achieve substantial ROI at scale (McKinsey 2026)
- Median ROI untuk yang berhasil: +159.8% dalam 24 bulan (IBM, 200 B2B deployments)
- Breakeven rata-rata: 8 bulan
- 60% LLM production errors = rate limits & timeouts (Datadog 2026) — bukan model quality

**Yang membedakan sukses vs gagal:**
- Bukan model atau teknologinya
- Bukan besarnya budget
- Tapi: kepemilikan yang jelas, data yang siap, integrasi yang dipikirkan, dan metrik sukses sebelum build

---

## 1. Use Case Selection Framework

### 1.1 Dua dimensi scoring yang paling penting

Setiap use case dinilai di dua sumbu:

```
         HIGH VALUE
              │
   SWEET SPOT ┼─────────── Build now
  (high value,│
  easy to do) │
              │
LOW ──────────┼────────────── HIGH FEASIBILITY
   (hard,     │
   no data)   │
              │
         LOW VALUE
```

**Dimensi Value** (skor 1–5 tiap kriteria):
- Business impact: seberapa besar pengaruh ke revenue/cost/risk
- Frequency: seberapa sering kebutuhan ini muncul
- Pain severity: seberapa menyakitkan kalau tidak diotomasi
- Strategic fit: sejajar dengan arah bisnis

**Dimensi Feasibility** (skor 1–5 tiap kriteria):
- Data readiness: apakah data tersedia dan bersih
- Integration complexity: sudah ada koneksi ke sistem yang dibutuhkan?
- Algorithm complexity: seberapa predictable output-nya?
- Team capability: tim bisa deliver dalam waktu yang ada?

### 1.2 Kriteria eliminasi awal

Langsung skip use case yang:
- ❌ Tidak ada data historis yang bisa dipakai untuk validasi output
- ❌ Butuh akurasi >99% untuk keputusan irreversible (medis, hukum, keuangan kritis)
- ❌ Tidak ada yang jelas bertanggung jawab ("semua orang tapi tidak ada yang beneran punya")
- ❌ Tidak ada cara mengukur sukses secara kuantitatif

### 1.3 Prioritisasi untuk enterprise AI consulting (konteks ICS)

Urutan rekomendasi untuk value tertinggi dengan feasibility tinggi:

| Tier | Type | Contoh | Why |
|---|---|---|---|
| 1 | Knowledge work automation | Draft proposal, summarize meeting | Data tersedia (dokumen), output bisa divalidasi manusia |
| 2 | Intelligent routing/triage | Email triage, ticket classification | Pattern jelas, error tolerance tinggi |
| 3 | Research & synthesis | Competitive analysis, RFI reading | Augment manusia, bukan replace |
| 4 | Process orchestration | Multi-step approval workflow | Butuh integrasi kuat, tapi ROI besar |
| 5 | Predictive analytics | Churn, demand forecast | Data historis dibutuhkan |

---

## 2. Technology Stack Selection

### 2.1 Framework selection — kerangka keputusan

Dari 2026: framework tidak lagi pembeda. Yang membedakan = kemampuan delivery di lapisan orkestrasi dan governance.

**Pilih LangGraph jika:**
- Butuh complex conditional routing (banyak "kalau A, lakukan X; kalau B, lakukan Y")
- Butuh production checkpointing (resume dari step tertentu kalau crash)
- Butuh fine-grained error recovery
- Tim sudah familiar Python
- Use case: stateful multi-step agent dengan human-in-the-loop

**Jangan mulai LangGraph jika:**
- Tim belum bisa Python intermediate
- Use case-nya linear dan simple (overkill)
- Deadline < 2 minggu (kurva belajarnya tidak trivial)

**Pilih CrewAI jika:**
- Butuh declarative agent definition (lebih mudah untuk non-engineer)
- Multi-agent dengan peran yang jelas dan relatif fixed
- Prototyping cepat

**Pilih AutoGen jika:**
- Butuh multi-agent conversation-based (agent saling chat untuk mencapai solusi)
- Research/analytical workflows

### 2.2 Protocol selection

**A2A (Agent-to-Agent, Google)** — untuk komunikasi antar agent:
- Published April 2025, by April 2026: 150+ org supporting, 22k+ GitHub stars
- Setiap major framework (LangGraph, CrewAI, LlamaIndex, Semantic Kernel, AutoGen) sudah native A2A support
- Core idea: agent diperlakukan sebagai black box — caller tidak perlu tahu model/prompt/tools dari agent B
- Pakai A2A ketika: agent A dan agent B bisa dipisah secara deployment, dijalankan oleh tim berbeda, atau butuh cross-vendor interoperability
- Jangan pakai A2A untuk: intra-process agent communication (overhead tidak worth it), agent yang berbagi state langsung

**MCP (Model Context Protocol, Anthropic)** — untuk tools & data sources:
- MCP = cara agent mengakses tools dan data (database, API, file system)
- A2A = cara agent-ke-agent berkomunikasi
- Keduanya komplementer, bukan kompetitif

**Rule of thumb: MCP = tools, A2A = agents**

### 2.3 LLM Gateway (LiteLLM)

Kapan perlu LiteLLM:
- Multiple LLM providers (Kiro + Bedrock + Ollama) → satu endpoint
- Butuh cost tracking per agent/team/use case
- Butuh rate limiting dan quota management
- Butuh fallback otomatis kalau satu provider down
- A2A Agent Gateway: register agent sebagai endpoint, route dari satu tempat

Kapan tidak perlu dulu:
- Single LLM provider, low volume
- POC/eksperimen — tambah setelah arsitektur dasar bekerja

---

## 3. Architecture Patterns

### 3.1 Lima pola yang dominan di production 2026

**Pattern 1 — Pipeline (sequential)**
```
Input → Agent A → Agent B → Agent C → Output
```
Best for: document processing, ETL dengan AI, step-by-step transformation
Anti-pattern: kalau salah satu step bisa gagal dan tidak bisa di-skip

**Pattern 2 — Fan-out (parallel orchestration)**
```
                 → Specialist A →
Orchestrator →   → Specialist B →  → Aggregator → Output
                 → Specialist C →
```
Best for: generate multiple documents sekaligus, parallel research
Anti-pattern: kalau hasil agent-agent bergantung satu sama lain

**Pattern 3 — Supervisor/Orchestrator-Worker**
```
Supervisor (LangGraph StateGraph)
  ├── Worker A (A2A Agent) — spesialisasi domain X
  ├── Worker B (A2A Agent) — spesialisasi domain Y
  └── Worker C (A2A Agent) — spesialisasi domain Z
```
Best for: use case kompleks dengan multiple sub-domain, enterprise automation
Anti-pattern: kalau overhead koordinasi melebihi nilai yang didapat

**Pattern 4 — Peer-to-Peer (collaborative)**
```
Agent A ↔ Agent B
```
Best for: checking/validation, A2A negotiation
Jarang dipakai di production enterprise karena sulit di-debug

**Pattern 5 — Hierarchical (multi-level)**
```
Coordinator
  ├── Sub-Orchestrator A
  │     ├── Worker A1
  │     └── Worker A2
  └── Sub-Orchestrator B
        └── Worker B1
```
Best for: enterprise-scale dengan banyak domain, mirip org chart perusahaan

### 3.2 Arsitektur lapisan (production-grade)

```
┌─────────────────────────────────────────────────────────┐
│  Layer 6: Observability                                  │
│  Logging · Cost tracking · Latency · Error rates        │
├─────────────────────────────────────────────────────────┤
│  Layer 5: Governance & Security                          │
│  Auth · Rate limiting · Audit log · Human-in-the-loop  │
├─────────────────────────────────────────────────────────┤
│  Layer 4: Gateway                                        │
│  LiteLLM · LLM routing · A2A agent routing              │
├─────────────────────────────────────────────────────────┤
│  Layer 3: Orchestration                                  │
│  LangGraph StateGraph · State management · Checkpoints  │
├─────────────────────────────────────────────────────────┤
│  Layer 2: Agent Execution                                │
│  A2A Server · Tool execution · Context management       │
├─────────────────────────────────────────────────────────┤
│  Layer 1: Foundation                                     │
│  LLM inference (Kiro CLI) · Data sources · MCP tools    │
└─────────────────────────────────────────────────────────┘
```

**Urutan build yang benar:** 1 → 2 → 3 → 4 → 5 → 6 (jangan skip layers)

### 3.3 State management (critical)

Kesalahan umum: menyimpan semua state di dalam konteks LLM.

Best practice:
- **Short-term state**: TypedDict di LangGraph StateGraph (messages, current task, decisions)
- **Working artifacts**: filesystem (`$SCRATCH`) atau object storage, referenced by handle
- **Long-term memory**: external store (database, vector store), retrieved per need
- **Checkpoints**: LangGraph built-in persistence untuk resume setelah failure

> *"Large tool outputs, notes, plans, recovered state, and handoffs should live outside the model context
> and be referenced by handles. This is the only reliable way to scale beyond short tasks."*
> — Modern Agent Harness Blueprint 2026

---

## 4. Implementation Phases: Pilot → Production

### Phase 0 — Discovery & Scoring (1–2 minggu)

Output yang harus ada sebelum lanjut:
- [ ] Use case dinilai di scoring matrix (value × feasibility)
- [ ] Data source diidentifikasi dan diakses (bukan "nanti ada")
- [ ] Baseline metrik diukur (berapa lama proses sekarang, berapa error rate)
- [ ] Owner use case ditentukan (1 orang, bukan "tim")
- [ ] Success criteria ditulis sebelum build: "dianggap sukses kalau X"

**Gate: kalau tidak ada baseline dan owner, jangan lanjut.**

### Phase 1 — Prototype / PoC (2–4 minggu, time-boxed)

Tujuan: validasi asumsi teknis, bukan build production system.

Best practices:
- Gunakan data real (bukan synthetic) sejak hari pertama
- Buat output bisa divalidasi oleh user domain — mereka yang tahu apakah hasilnya benar
- Test negative scenario: apa yang terjadi kalau input jelek?
- Jangan optimasi premature — selesaikan end-to-end dulu
- Document asumsi yang dibuat dan yang belum divalidasi

Metrik PoC yang bermakna:
- Output accuracy vs human benchmark (pakai subset 20–50 kasus)
- Latency per request
- Cost per request (kalau LLM berbayar)
- Edge case handling rate

**Gate: kalau accuracy tidak mendekati acceptable threshold, pivot use case sebelum production.**

### Phase 2 — Integration & Hardening (4–8 minggu)

Setelah PoC berhasil:
- Hubungkan ke data source nyata (bukan mock)
- Tambah error handling: retry, timeout, graceful fallback
- Tambah logging struktural (setiap agent call dicatat: input, output, latency, cost)
- Tambah human-in-the-loop untuk keputusan bernilai tinggi atau berisiko
- Security review: prompt injection, data leakage, unauthorized access

### Phase 3 — Production & Scaling (ongoing)

- Monitoring dashboard: cost, latency, error rate, accuracy drift
- Feedback loop: capture user corrections → improve prompts atau fine-tune
- Versioning: prompt versioning, model versioning
- Runbook: bagaimana kalau agent gagal? Siapa yang dihubungi?
- Cost governance: budget per use case, alert kalau melebihi

---

## 5. Best Practices Checklist

### Sebelum build

- [ ] Use case di-score, bukan dipilih karena "kelihatan keren"
- [ ] Data tersedia dan accessible sekarang
- [ ] Baseline metrik sudah diukur
- [ ] Owner + stakeholder sudah setuju definisi sukses
- [ ] Tech stack dipilih berdasarkan kebutuhan, bukan hype

### Saat build

- [ ] State dipisahkan: in-context (short), external (large artifacts), persistent (long-term)
- [ ] Setiap agent call bisa di-retry secara idempoten
- [ ] Human review gate untuk output dengan nilai tinggi atau risiko tinggi
- [ ] Error logging dari hari pertama (bukan tambah nanti)
- [ ] Prompt versioned (simpan versi prompt yang dipakai saat output)

### Sebelum go-live

- [ ] Test dengan real user, bukan hanya developer
- [ ] Negative test: input jelek, edge case, adversarial prompt
- [ ] Cost estimate di tangan
- [ ] Rollback plan ada
- [ ] User training / onboarding sudah disiapkan

### Setelah go-live

- [ ] Monitoring berjalan dari hari pertama
- [ ] Feedback channel dari user tersedia
- [ ] Review berkala: apakah masih akurat? Cost sesuai ekspektasi?
- [ ] Rencana improvement cycle (bukan "set and forget")

---

## 6. Failure Modes yang Harus Dihindari

### 1 — PoC yang tidak connect ke data nyata
Banyak proyek berhasil di demo dengan synthetic data, gagal di production karena data nyata lebih messy. **Validasi dengan data nyata dari minggu pertama.**

### 2 — Tidak ada metrik sebelum build
"Nanti kita lihat apakah bagus." Tanpa baseline, tidak ada cara tahu apakah AI lebih baik dari proses manual. **Ukur dulu sebelum build.**

### 3 — Satu agent untuk semua hal
Satu agent dengan 40+ tools dan 12,000-token system prompt adalah anti-pattern. Performance turun, debugging sulit, latency tinggi. **Pecah per domain, spesialisasi.**

### 4 — Tidak ada owner yang jelas
"Semua orang bertanggung jawab" = tidak ada yang bertanggung jawab. **Satu orang sebagai owner per use case.**

### 5 — Skip observability sampai ada masalah
60% production LLM errors adalah rate limits dan timeouts (Datadog 2026). Tidak tahu kalau tidak ada monitoring. **Logging dari hari pertama.**

### 6 — Pilot berhasil tapi tidak ada rencana scale
67% AI quality problems baru ketahuan dari user feedback setelah production (ICONIQ 2026). **Build feedback loop dari awal.**

### 7 — Pilih framework berdasarkan GitHub stars
GitHub stars bukan indikator production readiness atau fit untuk use case kamu. **Pilih berdasarkan requirement nyata.**

---

## 7. Success Stories & Angka Nyata

| Perusahaan | Use Case | Hasil |
|---|---|---|
| **Klarna** | Customer support AI | Waktu handle: 11 menit → 2 menit |
| **Kaiser Permanente** | Medical documentation AI | 16,000 jam dokumentasi saved |
| **vLLM enterprise case** | Self-hosted LLM vs OpenAI | 93% cost savings; 100% routing accuracy; 91% cache hit rate |
| **ChatGPT Enterprise (Fortune 500)** | Knowledge work automation | 40+ menit saved/hari per user, produktivitas naik 30% |
| **IBM B2B dataset (200 deployments)** | Rata-rata | ROI median +159.8% dalam 24 bulan, breakeven 8 bulan |

**Pattern dari yang berhasil:**
1. Mulai dari satu use case yang painfully clear, bukan "platform AI untuk semua"
2. Pilot time-boxed (4–8 minggu) dengan success criteria tertulis
3. User domain terlibat sejak hari pertama (bukan hanya IT)
4. Feedback loop dibangun sebelum scale

---

## 8. Stack Reference untuk LangGraph + A2A (Farhan's context)

### Core stack yang direkomendasikan

```
Inference:    Kiro CLI (headless, subprocess)
Orchestration: LangGraph Python (StateGraph, nodes, conditional edges)
Agent Protocol: A2A (Google, open standard, 150+ org support)
Gateway:      LiteLLM (optional — tambah setelah A2A dasar bekerja)
Deployment:   EC2/Lightsail (App A: existing instance; App B: playground)
Monitoring:   LangSmith (LangChain cloud observability untuk LangGraph)
```

### Learning sequence yang proven

```
Tahap 1: LangGraph alone
  → StateGraph, TypedDict, nodes, edges, conditional routing
  → Tools: subprocess Kiro CLI, Gmail MCP, Drive MCP
  → Target: satu workflow end-to-end, state dikelola dengan benar

Tahap 2: A2A Server TypeScript
  → Agent Card, task lifecycle (submitted→working→completed), JSON-RPC
  → Return structured results
  → Target: App B berdiri sendiri, bisa dipanggil via HTTP

Tahap 3: Connect LangGraph → A2A
  → LangGraph memanggil A2A client, menunggu task completion
  → Full end-to-end: human input → LangGraph → A2A → Kiro → response

Tahap 4: Add LiteLLM + Observability
  → Register App B ke LiteLLM sebagai A2A agent
  → Logging setiap call, cost tracking, latency dashboard

Tahap 5: Production hardening
  → Retry logic, error handling, human-in-the-loop
  → Prompt versioning, monitoring alert
```

### Anti-patterns khusus untuk stack ini

- ❌ Jangan coba integrate semua sekaligus (Kiro + LangGraph + A2A + LiteLLM) di tahap pertama
- ❌ Jangan run Kiro CLI secara synchronous untuk banyak request paralel (subprocess blocking)
- ❌ Jangan simpan credential Kiro di environment variable yang bisa terlog
- ❌ Jangan skip LangGraph checkpointing — kalau Kiro CLI timeout, workflow harus bisa resume

---

## 9. Quick Reference: Scoring Matrix Template

Isi sebelum commit membangun use case apapun:

```
Use Case: ___________________________
Owner: ___________________________
Date: ___________________________

SCORING (1=rendah, 5=tinggi):

VALUE
  Business impact:        __/5
  Frequency:              __/5
  Pain severity:          __/5
  Strategic alignment:    __/5
  Value subtotal:         __/20

FEASIBILITY
  Data readiness:         __/5
  Integration readiness:  __/5
  Algorithm complexity:   __/5 (5=simple/clear pattern)
  Team capability:        __/5
  Feasibility subtotal:   __/20

TOTAL: __/40

BASELINE (ukur sebelum build):
  Current process time: _____ menit/jam
  Error rate saat ini: ____%
  Frekuensi: _____× per hari/minggu

SUCCESS CRITERIA:
  Dianggap sukses jika: _____________________________
  Metrik terukur: _____________________________
  Target angka: _____________________________

GATE: proceed only if total ≥ 25/40 AND data_readiness ≥ 3
```

---

_Sources (paraphrased for compliance):_
- [Stanford Digital Economy Lab — Enterprise AI Playbook, 51 cases](https://digitaleconomy.stanford.edu/publication/enterprise-ai-playbook/)
- [McKinsey — Enterprise AI ROI report 2026](https://www.mckinsey.com/capabilities/quantumblack/our-insights)
- [IBM — AI ROI Dataset 200 B2B Deployments](https://community.ibm.com/)
- [Datadog — State of AI Engineering 2026](https://www.datadoghq.com/state-of-ai-engineering/)
- [Altimetrik — LLM Application Stack: 7 Architecture Patterns](https://www.altimetrik.com/white-papers/llm-application-stack-production-enterprise-ai-architecture-patterns/)
- [Google A2A Protocol docs](https://a2a-protocol.org/)
- [LangGraph production docs](https://langchain-ai.github.io/langgraph/)
- [LiteLLM A2A Gateway docs](https://docs.litellm.ai/docs/a2a)
- [Digital Applied — 5 Multi-Agent Patterns 2026](https://www.digitalapplied.com/blog/multi-agent-orchestration-5-patterns-that-work)
- [ICONIQ — State of AI Report, July 2026](https://iconiqcapital.com/)
- [Modern Agent Harness Blueprint 2026](https://gist.github.com/amazingvince/52158d00fb8b3ba1b8476bc62bb562e3)

_Content was paraphrased and synthesized for compliance with licensing restrictions._
