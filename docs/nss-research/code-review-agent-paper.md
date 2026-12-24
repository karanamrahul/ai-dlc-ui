# Which code-review architecture does the literature support for the public NSS trees?

**An evidence review with repository checks**

Bombadil Broadband. 24 December 2026. This is an internal research paper and has not been peer reviewed.

## Abstract

**Question.** Which automated code-review architecture does the published literature support for the public Networking Subsystem (NSS) host trees, and which parts of that support have been tested on NSS?

**Method.** We used a survey that cites 182 opened papers, compared review architectures using only results those papers state, and checked the resulting claims against build, style-check and source records made on 24 December 2026 for public NSS trees and mainline Linux. For 34 papers we also consulted the full text, to recover sample sizes and limits that the abstracts omit.

**Findings.** No opened paper measures automated review accuracy on NSS or Linux networking. The closest evidence is of two kinds: two systems that review Linux memory-management patches, and several analyzers that find bugs across the Linux kernel. Together with studies of deployed reviewers outside the kernel, this evidence favors a pipeline in which deterministic checks and versioned rules propose or constrain findings, one language model with bounded context reviews the change, a separate step filters its findings, and a person decides. The evidence does not favor a multi-agent design as the default. The repository records show why NSS review needs two parts of this design: pinning the revision, and limiting style checks to changed lines. They also show that a build gate is not yet available, because no recorded attempt produced a loadable NSS module.

**Conclusion.** The recommended architecture is an inference from adjacent evidence. Its precision, recall, acceptance and effect on NSS were **not measured**. Section 8 specifies the experiment that would test it.

## 1. Introduction

NSS host software is a set of out-of-tree Linux kernel modules that load firmware, exchange packets and messages with it over descriptor rings, and connect that path to ordinary Linux networking. Reviewing a change to it requires knowing the release branch, the system-on-chip (SoC) target and the kernel version, because the same source line can be compiled in one configuration and absent in another.

Automated reviewers are now common, and the reported results vary widely. One deployment reports that engineers act on 73% of findings [102]. Another study reports that developers rejected 56.3% of an agent's reviews [99]. Neither figure comes from kernel code. A team choosing a design for NSS therefore needs to know which results transfer, which might, and which do not.

This paper asks four questions:

- **RQ1.** Which review architectures have been measured on Linux kernel code, and what was measured?
- **RQ2.** How do the main architectures compare on the results their papers report?
- **RQ3.** Which architecture follows from that evidence for the public NSS trees?
- **RQ4.** How should a feedback loop for that architecture be evaluated, given the limits the papers state?

The paper contributes a comparison that reports sample sizes and limits next to each headline number, an architecture with the evidence for each stage, a table that separates recorded NSS facts from literature claims and from claims nobody has measured, and an evaluation protocol.

## 2. Method

### 2.1 Literature

The survey cites **182 opened papers, not 200**. Its search covered arXiv queries on code-review automation, plus four papers opened at publisher or author pages [1, 23, 25, 106]. Each paper was assigned to one group by the mechanism it adds.

**Table 1. Survey papers by primary architecture.**

| Group | Papers | Reference numbers |
| --- | ---: | --- |
| Rule or static analysis | 22 | [1–22] |
| Retrieval | 15 | [23–37] |
| Single language model | 27 | [38–64] |
| Multi-agent | 14 | [65–78] |
| Human feedback | 27 | [79–105] |
| Evaluation method | 77 | [106–182] |
| Total | 182 | |

Reference numbers in this paper are the survey's own numbers. For the 178 arXiv papers, titles and author counts were compared automatically with the live abstract pages, as were the numbers in entries that quote the abstract, and no mismatch was found. The four other papers were not reopened for this version.

We downloaded the full text of 34 papers that carry most of the argument. Two were read in full [19, 102]. In the others we read the evaluation, limitation or results passages needed for the claims made here. The tables mark the reading depth: **F** for full text, **P** for passages of the full text, and **A** for the abstract as recorded in the survey.

### 2.2 Repository records

Three project records from 24 December 2026 supply the NSS and Linux facts:

- **[S1]** builds, style checks and selftests on mainline Linux and 12 NSS-related trees
- **[S2]** strict style checks and build attempts on a wider set of NSS checkouts, including the 14.1 release tags
- **[S3]** line-level source reading of `nss-drv` and five sibling modules

Appendix A lists the revisions. The records contain no reviewer experiment and no hardware test.

### 2.3 How evidence was weighed

A result counts as **direct** if it measures automated review of Linux kernel patches, **adjacent** if it measures bug finding in Linux kernel code, and **indirect** if it measures review of other software. No result was combined with another. The papers use different defect definitions, denominators and judges, so a pooled average would have no meaning. Where this paper calculates an interval or a ratio from a published count, it says so.

## 3. The review target

The [NSS host architecture figure](nss-architecture.html) shows the recorded modules and connections. In short, `nss-drv` contains the core driver, a hardware abstraction layer (`nss-hal`) and data-plane code. `nss-hal` requests two firmware images, `qca-nss0.bin` and `qca-nss1.bin`. The driver owns host-to-NSS (H2N) and NSS-to-host (N2H) descriptor rings. `nss-dp` attaches Ethernet through the data-plane code, `nss-clients` holds host managers that use the driver, `qca-nss-ecm` manages connections, and `nss-ppe` is a sibling tree. The records do not establish the firmware's internals, which image owns which rings, or the exact path by which exception packets return to Linux.

Table 2 lists the recorded properties that constrain a reviewer.

**Table 2. Recorded NSS properties and what they require of a reviewer.** Source: [S1–S3].

| Property | What was recorded | Requirement |
| --- | --- | --- |
| Repository identity | The default branch of `nss-ppe` resolves to the same commit as the default branch of `nss-clients` (`b24e15db`), and its files match the clients tree. | Check that the checkout contains the intended module before reviewing. |
| Kernel version gates | In `nss-drv` 12.5, the socket-buffer reuse code compiles only for listed kernels up to 5.4. Release 13.0 adds 6.6 and an extra check that its own comment calls validated only on 6.6. | State the kernel version with each finding. |
| SoC gates | PPE host-node objects are built for `ipq60xx` and `ipq807x`. IPQ95xx uses a lighter data plane. Wi-Fi objects depend on `NSS_DRV_WIFIOFFLOAD_ENABLE`. | Review the configuration that compiles the changed lines. |
| Shared code across releases | `Makefile`, `nss_ppe.c`, `nss_wifi.c` and `nss_wifili.c` are identical in the 12.5 and 13.0 revisions examined. | Check whether a finding applies to more than one release. |
| Ring protocol | H2N transmit in 12.5 reads a local copy of the firmware index first, and rereads the firmware index only if the ring looks full. | Provide the lock, the index fields and both reads, not only the changed line. |
| Firmware boundary | The opened host code requests firmware by file name. No firmware specification was opened. | Mark claims about firmware behavior as unverifiable from these trees. |
| Build dependency | No NSS module built against mainline Linux (Section 7). | Do not report "build passed" until a matching vendor kernel is available. |

## 4. Architectures compared

### 4.1 Evidence from Linux kernel code (RQ1)

**Table 3. Results measured on Linux kernel code.** Percentages are the papers' own unless marked as calculated.

| System | Architecture | Reported result | What limits it | Read |
| --- | --- | --- | --- | --- |
| FLINT [19] | Rules mined from past review threads, retrieval, language model, filter | Direct. False-positive rate 35%. Coverage of known concurrency bugs higher than a model-only baseline by 21% (lock) and 14% (race). | Memory-management patches. The 35% is 7 of 20 sampled issues. Coverage uses 21 buggy and fixed pairs. The model-only variant did better on style, design and buffer-overflow cases, and generally on best-trial coverage. | F |
| DesignLore [35] | Retrieval of structured past design decisions, agent | Direct. F1 0.259, against 0.213 for the best baseline and 0.173 for the same agent without the added knowledge. | Memory-management patches, 72 series and 79 design trade-offs. Precision is 0.189. Matching was judged by language models. | P |
| KernelSleuth [15] | Typestate-guided agent | Adjacent. 80 real bugs in 109 reports, a 26.6% false-positive rate. | Three bug types on Linux 6.16. 54 of the 80 had already been fixed in later kernels. | P |
| BugLens [14] | Static taint analysis, then model filtering | Adjacent. Precision rose from 0.10 to 0.72 for one analyzer and from 0.04 to 0.33 for another, with no previously detected real bug lost. | Android kernel 4.14 device drivers. Recall is relative to bugs already known. | P |
| LLift [7] | Static analysis, then model triage | Adjacent. Precision 50%; 13 new bugs. | 26 positive reports. Linux 4.14, one bug type. Recall was estimated from samples. | P |
| TyPatch [22] | Model-written typestate rules, static analyzer | Adjacent. 559 distinct bugs in Linux 6.16, 121 confirmed by kernel developers. | Precision of the unfiltered report pools is 7.59% to 8.71%. | P |
| LLIF [8] | Statistical locking rules, context-sensitive analysis | Adjacent. Maintainers confirmed 24 bugs. False-positive rate 39.67% with context and heuristics, 68.83% without context. | Authors classified reports themselves and set 185 unknown cases aside in the 39.67% figure. | P |
| Tool-supported patches [3] | Checkpatch, Sparse, Smatch, Coverity and others | Adjacent. Tool-supported patches are increasingly adopted; manual patches are accepted more quickly. | Measures patch acceptance, not review quality. | P |

Three observations follow.

First, only FLINT and DesignLore evaluate review of kernel patches, and both do so on the memory-management subsystem. DesignLore's authors list this as a threat to external validity.

Second, networking code does appear in the adjacent evidence. LLift's table of true bugs includes files under `drivers/net/`, and TyPatch says its findings span networking and shows an example in a wireless WAN driver. These are bug-finding results. Neither paper reports a networking-only precision or evaluates review comments. **No opened paper measures automated review accuracy on NSS or Linux networking.**

Third, the samples are small. For FLINT's 7 false positives in 20, the 95% Wilson interval we calculate is 18% to 57%. FLINT's Table 6 lists 13 valid issues in 20 for FLINT and 9 in 20 for the model-only baseline. A sample of this size cannot resolve that difference (two-sided Fisher exact test, our calculation, p = 0.34). The paper's text gives the baseline's precision as 55%, while its table gives 45% precision and a 55% false-positive rate. We use the table, whose counts are consistent. FLINT therefore gives useful but preliminary support for mining rules from past reviews.

The consistent pattern is that an analyzer or a rule proposes a candidate and a later step removes false positives. BugLens and LLIF each isolate the value of that later step on kernel code. TyPatch shows what happens before it: more than 90% of raw reports were false.

### 4.2 Evidence from other software (RQ2)

**Table 4. Architecture comparisons outside the kernel.** All results are indirect.

| Design choice | Reported result | What limits it | Read |
| --- | --- | --- | --- |
| One agent or several [78] | Single-agent designs performed comparably to, and sometimes better than, multi-agent designs for comment generation and refinement. | 328 sampled Java instances; quality scored largely by a language-model judge. | P |
| Agentic patterns for warning triage [16] | Debate and self-consistency did not improve performance in most scenarios. | Classifies static-analysis warnings, not review comments. | A |
| Four specialized agents [77] | 96% accuracy in identifying issues in the investigated commits at Ericsson. | The abstract gives no single-agent comparison. | A |
| Fixed structure around one reviewer [73] | With the same model, F1 25.10% against 11.57% for a general coding agent. Precision 33.90% against 7.23%; recall 20.00% against 28.90%. Tokens fell by a factor of 5 to 15. | 200 pull requests, language-model matching. The gain is in precision; recall was lower. | P |
| Explicit specification rules [13] | 42% of suggestions adopted, against 22% for a baseline model. | One company. | A |
| Fine-tuned rule checker plus filter [89] | Precision rose over 18 weeks to a peak of 75.0%. | One company; 75.0% is the peak, not an average. | P |
| Static analysis plus model filtering [21] | 94% to 98% of false alarms removed with high recall. | 433 alarms, three bug types, one company's product. | A |
| Retrieved review examples [33] | One retrieved example worked best; adding more could reduce performance. | Scored by text similarity (BLEU). | A |
| Repository navigation plus review knowledge [37] | Average F1 gain of 44.2% for issue identification over strong baselines. | Relative gain; the abstract gives no absolute score. | A |
| More context in the prompt [171] | Eight models found 15% to 31% of human-flagged issues from the diff alone, and did worse with fuller context. | 100-request sample; 69.1% of the full dataset is Python. | P |

**Several agents are not clearly better than one.** The one paper that builds matched versions of both finds no general advantage for multiple agents [78], and a study of warning triage agrees [16]. Other multi-agent papers report gains over their own baselines [68–70], so the literature does not show that multiple agents never help. It does show that the extra cost needs its own justification.

**Structure and filtering raise precision, sometimes at the cost of recall.** OpenCodeReview's fixed file selection, limited tools and separate filter raised precision by a factor of more than four with one model while recall fell [73]. For a small maintainer group, that trade may be right. It must be reported, because a filter that hides true defects also raises precision.

**More context is not automatically better.** Two studies report losses from added context or examples [33, 171], while others report gains from selected context [35, 37]. What is selected appears to matter more than how much. This supports retrieving a small, inspectable set of items.

**Benchmark scores do not predict real performance.** One evaluation reports F1 of 0.847 on synthetic bugs and 0.066 on real pull requests, and 0.657 on diffs under 10 lines against 0.043 over 150 lines [149]. The strongest systems in another benchmark detect about one third of known defects [155]. A third reports 71.9% of bugs caught within an agent's top five comments [140]. The spread shows how strongly results depend on the task and the scoring.

**The input can attack the reviewer.** Adaptive adversarial comments defeated four vulnerability detectors in more than 90% of cases [143], and crafted pull-request metadata succeeded in 32 of 33 cases against two review pipelines [182]. A separate study found small, non-significant effects from simpler comments [150]. The conservative reading is that a language model must not be able to approve or merge on its own.

## 5. Recommended architecture (RQ3)

The evidence supports a **deterministic-first pipeline with one context-bounded model reviewer, an independent filter and a human decision**. Figure 1 shows the flow and Table 5 gives the reason for each stage.

**Figure 1. Proposed review architecture.** This is a design, not a measured system.

```mermaid
flowchart TD
  C["Proposed NSS change (untrusted input)"] --> S1["1. Pin the target: commit, release, SoC, kernel, flags"]
  S1 -->|wrong or unknown tree| X["Stop and report"]
  S1 --> S2["2. Deterministic checks on changed lines"]
  S2 --> S3["3. Bounded retrieval of rules, past decisions and source"]
  S3 --> S4["4. One model reviewer with limited context"]
  S4 --> S5["5. Independent filter"]
  S5 -->|unsupported| L["Logged, not shown"]
  S5 -->|supported| S6["6. Maintainer decides"]
  S6 --> S7["7. Feedback store: decision, reason, later outcome"]
  S7 -.->|only after a held-out test| S2
  S7 -.->|only after a held-out test| S3
```

**Table 5. Stages, evidence and status on NSS.**

| Stage | What it does | Evidence | Status on NSS |
| --- | --- | --- | --- |
| 1. Pin the target | Record repository, commit, release, SoC, kernel version and build flags. Stop if the tree is not the intended module. | Table 2 [S1–S3] | The need is recorded. The stage has not been built. |
| 2. Deterministic checks | Run checkpatch on changed lines, and Sparse, Smatch or Coccinelle where they apply. Run the vendor build when one exists. Apply written NSS rules. | [3, 8, 13, 22] | Only checkpatch was run. Finding quality not measured. |
| 3. Bounded retrieval | Fetch a few matching rules, past review decisions and the source they depend on, each with a link to its origin. | [19, 33, 35, 37] | Not measured. No NSS review corpus has been assembled. |
| 4. One model reviewer | Triage the candidates from stage 2 and look for further issues, using only the pinned context. Cite file, line and configuration. | [7, 14, 73, 78] | Not measured. |
| 5. Independent filter | Try to refute each finding against the source. Drop findings without support. Log every dropped finding. | [14, 73, 89] | Not measured. |
| 6. Human decision | A maintainer accepts or rejects each finding, with a reason, and alone approves the change. | [84, 143, 161, 182] | Not measured. |
| 7. Feedback store | Keep the pinned target, evidence, decision and later outcome. Change rules only after a held-out test. | [89, 102, 104] | Not measured. No labels exist. |

Four choices need explanation.

**Why deterministic checks come first.** They are the best-supported mechanism on kernel code, they are reproducible, and they tie a finding to a named rule. They are not sufficient. In a study of C and C++ projects, at least 76% of warnings in vulnerable functions were irrelevant to the vulnerability, and 22% of vulnerability-contributing commits received no warning [9]. The model reviewer must therefore be free to raise issues that no tool flagged, and those issues must be marked as model-only.

**Why the filter is separate.** OpenCodeReview's filter sees only the diff, so that it does not inherit the reviewer's reasoning [73]. NSS defects often depend on a gate or lock outside the diff, so we recommend giving the filter the cited source as well, but not the reviewer's argument. This is a departure from the published design and needs its own test.

**Why a person decides.** In a controlled experiment with 29 professional developers, starting from an automated review did not help them find more high-severity issues or save time [84]. Pull requests reviewed only by agents were merged less often than those reviewed only by people, 45.20% against 68.37% [161]. That is an observational comparison and does not show that the reviewer caused the difference. With the attack results in Section 4.2, it argues against automatic approval. Meta does land some low-risk changes automatically, behind risk gates and deterministic validation [96]. NSS has no recorded data from which such a risk score could be set.

**What the design leaves out.** It has no multi-agent debate, no whole-repository prompt, no fine-tuned model and no automatic merge. Each could be added if it beats this pipeline in the protocol of Section 8.

### Example of a finding record

The records contain a case that shows what the pipeline should produce. In `nss-dp` release 12.5, `nss_dp_main.c` lines 1036–1039 log an error and return 0 when the timestamp registers cannot be mapped, after the network device has been registered [S3]. A finding would carry the commit `1145ac46`, the path and lines, the rule "a probe function must not report success after a failed mapping", and a label of *pending*. It is a source-reading observation. No maintainer has confirmed it as a bug.

## 6. Evaluating the feedback loop (RQ4)

A feedback loop is useful only if it can show that a change to the reviewer made it better. The opened papers use three kinds of signal, and each has stated limits. The loop should report them separately.

**Table 6. Three signals and their stated limits.**

| Signal | Published use | Limits the papers state |
| --- | --- | --- |
| **Human accept or reject** | CodeRabbit study: 36.4% accepted, 7.3% discussed, 56.3% rejected, over 31,073 review and feedback pairs [99]. RevMate: 8.1% accepted at Mozilla and 7.2% at Ubisoft [27]. Beko: 73.8% resolved, 21.3% "Won't Fix" [88]. | Labels reflect workflow pressure as well as comment quality; automated judges agreed with them at ratios of about 0.44 to 0.62 [104]. "Ignored" feedback is noisy [97]. Google's system received explicit feedback on about 10% of comments [82]. |
| **Sampled precision** | BitsAI-CR samples and annotates online comments daily, generally no more than 10%, and trains on the errors found [89]. AutoCommenter used expert raters: suppressing 17 guideline links that raters found unhelpful raised the useful ratio from 60% to 74% for raters and from 54% to 66% for developers [82]. | Precision does not show whether developers accept a comment, and manual assessment is costly [89]. Precision says nothing about missed defects or what a filter dropped [177]. |
| **Outcome checks** | BitsAI-CR's Outdated Rate, the share of flagged code later modified, reached 26.7% for Go, against 35% to 46% for human comments [89]. RovoDev: 38.70% of comments led to a code change in a week of July 2025, against 44.45% for human comments [100]. Roblox: action on findings rose from 24% to 73%, and 91% of clean sign-offs held up [102]. | A later edit does not prove that the comment caused it [89]. Platform status was 77.0% accurate against 100 manual labels, and 21.9% of 5,197 acted-on comments involved a change in another file [105]. Resolution rate alone can hide a poor signal-to-noise ratio [156]. |

### 6.1 Reading the signals together

The signals answer different questions, and none is a substitute for another.

- **Accepted and later changed** is the strongest evidence of usefulness.
- **Correct in the sample but rarely acted on** suggests a true but unhelpful rule. BitsAI-CR considers retiring such rules [89].
- **Acted on but wrong in the sample** is a warning that developers may be following bad advice.
- **Rejected as out of scope or already known** is not evidence that the finding was false. The rejection reason must be stored.

Speed is a separate outcome and the evidence is mixed. Atlassian reports a 30.8% lower median cycle time for pull requests that received its reviewer's comments [100]. At Beko, average pull-request closure time rose from 5 hours 52 minutes to 8 hours 20 minutes [88]. Google's controlled comparison found no significant change in review duration [82].

### 6.2 What the loop must not claim

Accept, reject and outcome signals exist only for comments that were shown. They cannot reveal a defect the reviewer missed. A curated test suite is needed for that. Roblox maintains more than 600 historical pull requests, including nearly 500 with known defects and more than 100 clean or edge-case changes where the reviewer should stay silent, and engineers validate the labels [102].

The deployment papers do not isolate the effect of the feedback loop as a whole. At ByteDance, the rule taxonomy and the two-stage design were introduced during the period in which precision rose [89]. Roblox reports higher acceptance over time without separating the causes [102]. AutoCommenter comes closest, by measuring what one change, suppressing unhelpful guideline links, did to its historical comments [82]. A rise over time is therefore not enough. Each rule or prompt change should be compared with the previous version on the same held-out cases before release.

## 7. Claims checked against the recorded results

Each claim has one status. **Recorded** means a check on NSS or Linux supports it. **Not supported** or **Contradicted** means the checks fail to support it or show it to be false. **Literature only** means papers support it but it was not measured on NSS. **Not measured** means no evidence was collected.

**Table 7. Claims and their status.**

| Claim | Status | Evidence |
| --- | --- | --- |
| A reviewer can open the wrong NSS tree by following the default branch. | **Recorded** | `nss-ppe` and `nss-clients` defaults share commit `b24e15db`. Style checks gave identical counts on both: 248 files, 236 errors, 4,932 warnings [S2]. |
| Kernel style checks can run on NSS source. | **Recorded** | checkpatch ran on 1,683 files in 12 NSS-related trees [S1]. |
| Whole-file style counts identify NSS defects. | **Not supported** | All 1,683 files produced messages, so the result does not separate one file from another. One tree, `qca-ssdk`, produced 82,172 of 84,901 errors. In mainline networking, 3,307 of 8,066 files (41%, calculated) did so [S1]. |
| Style counts depend slightly on the script and options. | **Recorded** | `nss-drv` gave 906 errors and 3,988 warnings in both campaigns. `nss-clients` gave 239 and 236 errors, and `nss-macsec` 232 and 228, at the same commits under different options and scripts [S1, S2]. |
| A build result can gate NSS review today. | **Not supported** | No NSS module produced a `.ko`. `nss-drv` stopped at a missing `nss_arch.h`, `nss-dp` at `linux/switch.h`, and `nss-clients` with its options enabled at `ref/ref_vsi.h` [S1]. No matching vendor kernel was cloned, so this does not show that the code is broken. |
| A zero exit code proves that code was compiled. | **Contradicted** | `nss-clients` exited 0 without its options and compiled no client object [S1]. |
| Mainline Linux networking builds in this environment. | **Recorded** | Default configuration only, x86-64, at commit `19ccdec1`. Many network options were unset, including bridge and TUN. The kernel was not booted [S1]. |
| Selected Linux network selftests pass. | **Recorded, limited** | For example, `bind_wildcard` 133 of 133 and `udp_splice_checksum` 54 of 54. They ran on the host's 6.12 kernel, not the kernel that was built. The 135-script suite was not run [S1]. |
| NSS tests pass. | **Not measured** | No NSS test could be built and run [S1, S2]. |
| The 32 source observations on sibling modules are real defects. | **Not measured** | They come from reading source. No maintainer or test has confirmed them [S3]. |
| Sparse, Smatch, Coccinelle or typestate checks find NSS defects. | **Literature only** | Kernel results exist [3, 8, 15, 22]. None of these tools was run on NSS. |
| Retrieving past reviews improves NSS review. | **Literature only** | Measured on Linux memory management [19, 35]. |
| A separate filter improves precision on NSS. | **Literature only** | Measured on kernel driver bug reports and on other software [14, 21, 73]. |
| One agent is as good as several on NSS. | **Literature only** | Measured on Java [78]. |
| The recommended reviewer has a given precision, recall or acceptance rate on NSS. | **Not measured** | No reviewer was run on labeled NSS changes. |
| The recommended reviewer saves time or prevents field failures. | **Not measured** | No deployment and no hardware test. |

The checks change the design in three ways. The pipeline must verify the tree's identity before anything else. Style tools must report only on changed lines, because every NSS-related file already produces messages. The build stage must report what was compiled, not only the exit code.

## 8. Evaluation protocol

This protocol is proposed. It has not been run.

**Cases.** Collect NSS changes with a known outcome: fixes traced to the change that introduced the defect, and clean changes that needed no later fix. Pin each to its commit, SoC and kernel version. Two NSS maintainers label each case independently, and their agreement is reported. Any rule or past review used for retrieval must be older than the change under test, as DesignLore requires for its corpus [35].

**Arms.** Run the same cases, with the same model version and token limit, through:

1. deterministic checks only
2. one model with the diff only
3. the full pipeline
4. the full pipeline without retrieval
5. the full pipeline without the filter
6. a multi-agent version of the full pipeline

**Primary outcomes.** Known defects found; share of comments judged correct by maintainers who do not know which arm produced them; and comments raised on clean changes. For the filter, also report the correct findings it dropped.

**Analysis.** Fix the outcomes and the comparison before looking at results. Treat the change, not the comment, as the unit of analysis, because comments on one change are related. One study found that its apparent gains no longer reached significance after it accounted for clustering [177]. Repeat each run, since model output varies even at temperature zero [133].

**Sample size.** Estimating a proportion near 50% to within 10 percentage points at 95% confidence needs about 97 independent comments. This is standard arithmetic and is a lower bound, since clustering increases it. Table 3 shows why it matters: FLINT's precision rests on 20 issues.

**Live phase.** If the full pipeline finds more known defects than arm 1 without more comments on clean changes than arm 2, run it in shadow mode, with findings visible only to the evaluators. Then show findings to maintainers and collect the three signals in Section 6.

**What would change the recommendation.** Drop retrieval if arm 4 matches arm 3. Drop or redesign the filter if it removes correct findings at a rate the maintainers will not accept. Adopt several agents if arm 6 finds more defects at the same rate of false comments and an acceptable cost. If arm 1 matches arm 3, a language model is not justified for this code.

## 9. Threats to validity

**Transfer.** The main threat is that the evidence comes from other code. Direct kernel evidence covers memory management. NSS adds a firmware boundary, vendor kernels and SoC gates that none of those studies includes.

**Coverage.** The survey searched mainly arXiv and does not claim to be exhaustive. Many of its papers are preprints. A relevant study of networking review may exist outside it. The statement that no paper measures NSS or Linux networking review applies to the 182 opened papers.

**Reading depth.** Most of the 182 papers are represented by their abstracts. Results marked **A** in the tables may carry limits that the abstract does not mention. Classification into architecture groups was a judgment, and hybrid systems could reasonably be placed elsewhere.

**Comparability.** The tables place results side by side to show their conditions. A 35% false-positive rate, 50% precision and 73% acceptance do not lie on one scale.

**Reported by builders.** Several deployment results come from the companies that built the systems [82, 89, 100, 102]. Few include a randomized comparison.

**Repository records.** Builds used mainline Linux and missing vendor headers, so build failures reflect the environment. Style counts depend on the script version and options. The builds and style checks used default branches and 14.1 tags, while most source reading used release 12.5, so results from one should not be attributed to the other.

**Our recommendation.** Combining stages that were each supported separately does not show that the combination works. Stages can interact, and only the experiment in Section 8 can show how.

## 10. Conclusion

For the public NSS trees, the opened literature best supports a pipeline that pins the target, runs deterministic checks, retrieves a small set of traceable rules and past decisions, uses one language model to review within that context, filters its findings separately, and leaves the decision to a maintainer. The support is adjacent, not direct. The strongest kernel results concern bug finding and memory-management review, and no opened paper measures automated review accuracy on NSS or Linux networking.

The recorded checks establish the constraints the design must respect: default branches can point to the wrong tree, every NSS-related source file already produces style messages, and no NSS module has yet been built in this environment. They do not establish that the reviewer works. The next step is to assemble labeled NSS changes and run the comparison in Section 8, starting with deterministic checks alone as the baseline to beat.

## Appendix A. Revisions examined

**Table A1. Revisions behind the statements in this paper.** NSS trees are under `https://git.codelinaro.org/clo/qsdk/oss/lklm/`.

| Tree | Branch or tag | Commit | Used for |
| --- | --- | --- | --- |
| Linux | `master` (7.4.0) | `19ccdec18fd37b0d8444f1eccf231f2e344450a2` | Build, style, selftests |
| `nss-drv` | `caf_migration/11.4.0.5.r3` | `60eaf5c50118a04a25a97dc85c51ae04f70ed2cd` | Build, style |
| `nss-drv` | 12.5 | `53a0dc122ec7dc098ba7057147be3916f17de197` | Source reading |
| `nss-drv` | 13.0 | `d5ee67bd84d1ee7ed81eb6758e62a6db5a0cf4c7` | Source reading |
| `nss-drv` | `NHSS.QSDK.14.1.r4-00015-O` | `673b3e484faefe3324b209f888f1061a6b1776e3` | Style (strict) |
| `nss-dp` | `caf_migration/11.4.0.5.r3` | `db3eb5dd015c782491f316c3049302107ca52a8b` | Build, style |
| `nss-dp` | `NHSS.QSDK.12.5` | `1145ac46a0c0c63170d2973949c398300aad5b93` | Source reading |
| `nss-clients`, `nss-ppe` | `caf_migration/11.4.0.5.r3` | `b24e15dbd8ff0a46c25fd0b58693cd6203114484` | Style and identity check; build of `nss-clients` |
| `nss-clients` | `NHSS.QSDK.12.5` | `1bcef1647804d08e3d00b6f651086878786494e0` | Source reading |
| `qca-nss-ecm` | `NHSS.QSDK.12.5` | `30fbfa493d700270ac6c14685290f340b6ead28c` | Source reading |
| `nss-ppe` | `NHSS.QSDK.12.5` | `5b47e840a5e2d927bcfdd40183afbd5b33aca209` | Source reading |
| `nss-gmac` | `NHSS.QSDK.12.5` | `171767947467662f2407d0cfff26dfb136c3fb4a` | Source reading |

[S1] ran checkpatch with `--no-tree --terse -f` and without `--strict`. [S2] used version 0.32 with `--no-tree --file --strict --show-types`. NSS builds in [S1] used `make -C <linux> M=<tree> modules` after `defconfig`, `prepare` and `modules_prepare`.

## Project records

- **[S1]** *Linux networking and public NSS check results*, 24 December 2026. Project record `linux-nss-test-results.md`.
- **[S2]** *Public NSS module check results*, 24 December 2026. Project record `nss-module-test-results.md`.
- **[S3]** Source reviews of `nss-drv` and its sibling modules, December 2026. Project records `nss-drv-qsdk-review.md` and `nss-sibling-module-review.md`.

These records are kept with the project and are not published with this paper. The commits and commands above allow the checks to be repeated.

## References

The list contains all 182 papers cited by the survey, in survey order.

**[1]** Vipin Balachandran. *Reducing human effort and improving quality in peer code reviews using automatic static analysis and reviewer recommendation*. ICSE 2013, 2013. <https://ieeexplore.ieee.org/document/6606642/>

**[2]** Nicolas Palix, Gaël Thomas, Suman Saha, Christophe Calvès, Gilles Muller, Julia L. Lawall. *Faults in Linux 2.6*. ACM Transactions on Computer Systems 32(2), pp. 1–40; arXiv:1407.4346, 2014. <https://arxiv.org/abs/1407.4346>

**[3]** Anil Koyuncu, Tegawendé F. Bissyandé, Dongsun Kim, Jacques Klein, Martin Monperrus, Yves Le Traon. *Impact of Tool Support in Patch Construction*. ISSTA 2017; arXiv:1812.07416, 2017. <https://arxiv.org/abs/1812.07416>

**[4]** Neela Sawant, Srinivasan H. Sengamedu. *Code Compliance Assessment as a Learning Problem*. arXiv:2209.04602, 2022. <https://arxiv.org/abs/2209.04602>

**[5]** Rajdeep Mukherjee, Omer Tripp, Ben Liblit, Michael Wilson. *Static Analysis for AWS Best Practices in Python Code*. arXiv:2205.04432, 2022. <https://arxiv.org/abs/2205.04432>

**[6]** Feiyang Tang, Bjarte M. Østvold, Magiel Bruntink. *Helping Code Reviewer Prioritize: Pinpointing Personal Data and its Processing*. arXiv:2306.11495, 2023. <https://arxiv.org/abs/2306.11495>

**[7]** Haonan Li, Yu Hao, Yizhuo Zhai, Zhiyun Qian. *The Hitchhiker's Guide to Program Analysis: A Journey with Large Language Models*. arXiv:2308.00245, 2023. <https://arxiv.org/abs/2308.00245>

**[8]** Niels Dossche, Bert Abrath, Bart Coppens. *A Context-Sensitive, Outlier-Based Static Analysis to Find Kernel Race Conditions*. arXiv:2404.00350, 2024. <https://arxiv.org/abs/2404.00350>

**[9]** Wachiraphan Charoenwet, Patanamon Thongtanunam, Van-Thuan Pham, Christoph Treude. *An Empirical Study of Static Analysis Tools for Secure Code Review*. ISSTA 2024; arXiv:2407.12241, 2024. <https://arxiv.org/abs/2407.12241>

**[10]** Shweta Ramesh, Joy Bose, Hamender Singh, A K Raghavan, Sujoy Roychowdhury, Giriprasad Sridhara, Nishrith Saini, Ricardo Britto. *Automated Code Review Using Large Language Models at Ericsson: An Experience Report*. ICSME 2025; arXiv:2507.19115, 2025. <https://arxiv.org/abs/2507.19115>

**[11]** Busra Icoz, Goksel Biricik. *Automated Code Review Using Large Language Models with Symbolic Reasoning*. arXiv:2507.18476, 2025. <https://arxiv.org/abs/2507.18476>

**[12]** Imen Jaoua, Oussama Ben Sghaier, Houari Sahraoui. *Combining Large Language Models with Static Analyzers for Code Review Generation*. arXiv:2502.06633, 2025. <https://arxiv.org/abs/2502.06633>

**[13]** Kai Wang, Bingcheng Mao, Shuai Jia, Yujie Ding, Dongming Han, Tianyi Ma, Bin Cao. *SGCR: A Specification-Grounded Framework for Trustworthy LLM Code Review*. ASE 2025; arXiv:2512.17540, 2025. <https://arxiv.org/abs/2512.17540>

**[14]** Haonan Li, Hang Zhang, Kexin Pei, Zhiyun Qian. *The Hitchhiker's Guide to Program Analysis, Part II: Deep Thoughts by LLMs*. arXiv:2504.11711, 2025. <https://arxiv.org/abs/2504.11711>

**[15]** Tuo Li, Shi-Min Hu. *A Typestate-Guided Agent with Multi-Dimensional Kernel Knowledge for Cost-Effective Bug Detection*. arXiv:2612.12419, 2026. <https://arxiv.org/abs/2612.12419>

**[16]** Lakmal Deshapriya, Sherlock A. Licorish, Brendon J. Woodford, Grant Dick. *Beyond Benchmarks: Evaluating Large Language Models and Agentic Patterns for Static Code Analysis Warning Classification*. arXiv:2611.19086, 2026. <https://arxiv.org/abs/2611.19086>

**[17]** Zhuo Chen, Boyang Wang, Xiyue Zhang, Xiaoyun Xu, Ahmad-Reza Sadeghi, Stjepan Picek, Lichao Wu. *From Verdict to Diagnosis: Attributable Security Review of Pull Requests*. arXiv:2608.25730, 2026. <https://arxiv.org/abs/2608.25730>

**[18]** Sayan Mandal, Hua Jiang. *Grounded AI for Code Review: Resource-Efficient Large-Model Serving in Enterprise Pipelines*. arXiv:2510.10290, 2026. <https://arxiv.org/abs/2510.10290>

**[19]** Chih-En Lin, Attreyee Mukherjee, Ajay Rawat, Ruqi Zhang, Pedro Fonseca. *Learning From Developers: Towards Reliable Patch Validation at Scale for Linux*. arXiv:2603.24825, 2026. <https://arxiv.org/abs/2603.24825>

**[20]** Mohd Ruhul Ameen, Md Takrim Ul Alam, Akif Islam. *QASecClaw: A Multi-Agent LLM Approach for False Positive Reduction in Static Application Security Testing*. arXiv:2605.01885, 2026. <https://arxiv.org/abs/2605.01885>

**[21]** Xueying Du, Jiayi Feng, Yi Zou, Wei Xu, Jie Ma, Wei Zhang, Sisi Liu, Xin Peng, Yiling Lou. *Reducing False Positives in Static Bug Detection with LLMs: An Empirical Study in Industry*. arXiv:2601.18844, 2026. <https://arxiv.org/abs/2601.18844>

**[22]** Ruoyu Wang, Tuo Li, Jia Li. *TyPatch: Transforming Patches into Typestate Rules for Kernel Bug Detection*. arXiv:2609.13728, 2026. <https://arxiv.org/abs/2609.13728>

**[23]** Anshul Gupta, Neel Sundaresan. *Intelligent code reviews using deep learning*. KDD 2018 Deep Learning Day, 2018. <https://www.kdd.org/kdd2018/files/deep-learning-day/DLDay18_paper_40.pdf>

**[24]** Balwinder Sodhi, Shipra Sharma. *Using StackOverflow content to assist in code review*. arXiv:1803.05689, 2018. <https://arxiv.org/abs/1803.05689>

**[25]** Yang Hong, Kla Tantithamthavorn, Patanamon Thongtanunam, Aldeida Aleti. *CommentFinder: a simpler, faster, more accurate code review comments recommendation*. ESEC/FSE 2022, 2022. <https://2022.esec-fse.org/details/fse-2022-research-papers/41/CommentFinder-A-Simpler-Faster-More-Accurate-Code-Review-Comments-Recommendation>

**[26]** Shadikur Rahman, Umme Ayman Koana, Maleknaz Nayebi. *Example Driven Code Review Explanation*. ESEM 2022; arXiv:2207.11627, 2022. <https://arxiv.org/abs/2207.11627>

**[27]** Doriane Olewicki, Leuson Da Silva, Suhaib Mujahid, Arezou Amini, Benjamin Mah, Marco Castelluccio, Sarra Habchi, Foutse Khomh, Bram Adams. *Impact of LLM-based Review Comment Generation in Practice: A Mixed Open-/Closed-source User Study*. arXiv:2411.07091, 2024. <https://arxiv.org/abs/2411.07091>

**[28]** Panya Trakoolgerntong, Tao Xiao, Masanari Kondo, Chaiyong Ragkhitwetsagul, Morakot Choetkiertikul, Pattaraporn Sangaroonsilp, Yasutaka Kamei. *AILINKPREVIEWER: Enhancing Code Reviews with LLM-Powered Link Previews*. arXiv:2511.09223, 2025. <https://arxiv.org/abs/2511.09223>

**[29]** John Naulty, Eason Chen, Joy Wang, George Digkas, Kostas Chalkias. *Bugdar: AI-Augmented Secure Code Review for GitHub Pull Requests*. arXiv:2503.17302, 2025. <https://arxiv.org/abs/2503.17302>

**[30]** Yuxin Zhang, Yuxia Zhang, Zeyu Sun, Yanjie Jiang, Hui Liu. *LAURA: Enhancing Code Review Generation with Context-Enriched Retrieval-Augmented LLM*. ASE 2025, pp. 2983–2995; arXiv:2512.01356, 2025. <https://arxiv.org/abs/2512.01356>

**[31]** Fannar Steinn Aðalsteinsson, Björn Borgar Magnússon, Mislav Milicevic, Adam Nirving Davidsson, Chih-Hong Cheng. *Rethinking Code Review Workflows with LLM Assistance: An Empirical Study*. arXiv:2505.16339, 2025. <https://arxiv.org/abs/2505.16339>

**[32]** Hyunsun Hong, Jongmoon Baik. *Retrieval-Augmented Code Review Comment Generation*. arXiv:2506.11591, 2025. <https://arxiv.org/abs/2506.11591>

**[33]** Qianru Meng, Xiao Zhang, Zhaochen Ren, Joost Visser. *When More Retrieval Hurts: Retrieval-Augmented Code Review Generation*. arXiv:2511.05302, 2025. <https://arxiv.org/abs/2511.05302>

**[34]** Wachiraphan Charoenwet, Kla Tantithamthavorn, Patanamon Thongtanunam, Hong Yi Lin, Minwoo Jeong, Ming Wu. *AgenticSCR: An Autonomous Agentic Secure Code Review for Immature Vulnerabilities Detection*. ASE 2026, Industry Track; arXiv:2601.19138, 2026. <https://arxiv.org/abs/2601.19138>

**[35]** Zhenhao Zhou, Kai Yu, Ying Wang, Zhiqiang Yuan, Junhao Zeng, Yijian Wu, Chong Wang, Xin Peng. *Benchmarking and Enhancing Design-Aware Code Review in the Linux Kernel*. arXiv:2610.21925, 2026. <https://arxiv.org/abs/2610.21925>

**[36]** Kexin Sun, Yucong Guan, Jiaqi Sun, Hongyu Kuang, Guoping Rong, Dong Shao, He Zhang, Xiaoxing Ma, Christoph Treude. *Improving LLM-Based Go Code Review through Issue-List Generation and Context Augmentation*. arXiv:2606.01859, 2026. <https://arxiv.org/abs/2606.01859>

**[37]** Shuochuan Li, Dong Wang, Patanamon Thongtanunam, Zan Wang, Wentao Zou, Pengnian Qi, Guangtai Liang, Junjie Chen. *RAVEN: Repository-Aware Code Review via Context Navigation and Reusable Review Knowledge*. arXiv:2612.34761, 2026. <https://arxiv.org/abs/2612.34761>

**[38]** Rosalia Tufano, Luca Pascarella, Michele Tufano, Denys Poshyvanyk, Gabriele Bavota. *Towards Automating Code Review Activities*. ICSE 2021; arXiv:2101.02518, 2021. <https://arxiv.org/abs/2101.02518>

**[39]** Lingwei Li, Li Yang, Huaxi Jiang, Jun Yan, Tiejian Luo, Zihan Hua, Geng Liang, Chun Zuo. *AUGER: Automatically Generating Review Comments with Pre-training Models*. ESEC/FSE 2022; arXiv:2208.08014, 2022. <https://arxiv.org/abs/2208.08014>

**[40]** Zhiyu Li, Shuai Lu, Daya Guo, Nan Duan, Shailesh Jannu, Grant Jenks, Deep Majumder, Jared Green, Alexey Svyatkovskiy, Shengyu Fu, Neel Sundaresan. *Automating Code Review Activities by Large-Scale Pre-training*. ESEC/FSE 2022; arXiv:2203.09095, 2022. <https://arxiv.org/abs/2203.09095>

**[41]** Rosalia Tufano, Simone Masiero, Antonio Mastropaolo, Luca Pascarella, Denys Poshyvanyk, Gabriele Bavota. *Using Pre-Trained Models to Boost Code Review Automation*. ICSE 2022; arXiv:2201.06850, 2022. <https://arxiv.org/abs/2201.06850>

**[42]** Qi Guo, Junming Cao, Xiaofei Xie, Shangqing Liu, Xiaohong Li, Bihuan Chen, Xin Peng. *Exploring the Potential of ChatGPT in Automated Code Refinement: An Empirical Study*. arXiv:2309.08221, 2023. <https://arxiv.org/abs/2309.08221>

**[43]** Junyi Lu, Lei Yu, Xiaojia Li, Li Yang, Chun Zuo. *LLaMA-Reviewer: Advancing Code Review Automation with Large Language Models through Parameter-Efficient Fine-Tuning*. ISSRE 2023; arXiv:2308.11148, 2023. <https://arxiv.org/abs/2308.11148>

**[44]** Zelin Zhao, Zhaogui Xu, Jialong Zhu, Peng Di, Yuan Yao, Xiaoxing Ma. *The Right Prompts for the Job: Repair Code-Review Defects with Large Language Model*. arXiv:2312.17485, 2023. <https://arxiv.org/abs/2312.17485>

**[45]** Oussama Ben Sghaier, Lucas Maes, Houari Sahraoui. *Unity is Strength: Cross-Task Knowledge Distillation to Improve Code Review Generation*. arXiv:2309.03362, 2023. <https://arxiv.org/abs/2309.03362>

**[46]** Zeeshan Rasheed, Malik Abdul Sami, Muhammad Waseem, Kai-Kristian Kemell, Xiaofeng Wang, Anh Nguyen, Kari Systä, Pekka Abrahamsson. *AI-powered Code Review with LLMs: Early Results*. arXiv:2404.18496, 2024. <https://arxiv.org/abs/2404.18496>

**[47]** Tajmilur Rahman, Rahul Singh, Mir Yousuf Sultan. *Automating Patch Set Generation from Code Review Comments Using Large Language Models*. arXiv:2406.04346, 2024. <https://arxiv.org/abs/2406.04346>

**[48]** Jahnavi Kumar, Sridhar Chimalakonda. *Code Review Automation Via Multi-task Federated LLM -- An Empirical Study*. arXiv:2412.15676, 2024. <https://arxiv.org/abs/2412.15676>

**[49]** Lishui Fan, Jiakun Liu, Zhongxin Liu, David Lo, Xin Xia, Shanping Li. *Exploring the Capabilities of LLMs for Code Change Related Tasks*. arXiv:2407.02824, 2024. <https://arxiv.org/abs/2407.02824>

**[50]** Genevieve Caumartin, Qiaolin Qin, Sharon Chatragadda, Janmitsinh Panjrolia, Heng Li, Diego Elias Costa. *Exploring the Potential of Llama Models in Automated Code Refinement: A Replication Study*. arXiv:2412.02789, 2024. <https://arxiv.org/abs/2412.02789>

**[51]** Chanathip Pornprasit, Chakkrit Tantithamthavorn. *Fine-Tuning and Prompt Engineering for Large Language Models-based Code Review Automation*. arXiv:2402.00905, 2024. <https://arxiv.org/abs/2402.00905>

**[52]** Oussama Ben Sghaier, Houari Sahraoui. *Improving the Learning of Code Review Successive Tasks with Cross-Task Knowledge Distillation*. FSE 2024; arXiv:2402.02063, 2024. <https://arxiv.org/abs/2402.02063>

**[53]** Md. Asif Haider, Ayesha Binte Mostofa, Sk. Sabit Bin Mosaddek, Anindya Iqbal, Toufique Ahmed. *Prompting and Fine-tuning Large Language Models for Automated Code Review Comment Generation*. arXiv:2411.10129, 2024. <https://arxiv.org/abs/2411.10129>

**[54]** Kexin Sun, Hongyu Kuang, Sebastian Baltes, Xin Zhou, He Zhang, Xiaoxing Ma, Guoping Rong, Dong Shao, Christoph Treude. *Does AI Code Review Lead to Code Changes? A Case Study of GitHub Actions*. arXiv:2508.18771, 2025. <https://arxiv.org/abs/2508.18771>

**[55]** Yongda Yu, Guohao Shi, Xianwei Wu, Haochuan He, XueMing Gu, Qianqian Zhao, Kui Liu, Qiushi Wang, Zhao Tian, Haifeng Shen, Guoping Rong. *Fine-Tuning LLMs to Analyze Multiple Dimensions of Code Review: A Maximum Entropy Regulated Long Chain-of-Thought Approach*. arXiv:2509.21170, 2025. <https://arxiv.org/abs/2509.21170>

**[56]** Igli Begolli, Meltem Aksoy, Daniel Neider. *Fine-Tuning Multilingual Language Models for Code Review: An Empirical Study on Industrial C# Projects*. arXiv:2507.19271, 2025. <https://arxiv.org/abs/2507.19271>

**[57]** Lin Li, Xinchun Yu, Xinyu Chen, Peng Liang. *Knowledge-Guided Prompt Learning for Request Quality Assurance in Public Code Review*. ACM TOSEM; arXiv:2410.21673, 2025. <https://arxiv.org/abs/2410.21673>

**[58]** Robert Heumüller, Frank Ortmeier. *On Assessing the Relevance of Code Reviews Authored by Generative Models*. arXiv:2512.15466, 2025. <https://arxiv.org/abs/2512.15466>

**[59]** Jiaxin Yu, Peng Liang, Yujia Fu, Amjed Tahir, Mojtaba Shahin, Chong Wang, Yangxiao Cai. *An Insight into Security Code Review with LLMs: Capabilities, Obstacles, and Influential Factors*. arXiv:2401.16310, 2026. <https://arxiv.org/abs/2401.16310>

**[60]** Xinyuan Song, Hasibul Haque, Jay Somasundaram, Ryan Turner, Bowen Zhu, Liang Zhao. *CIVER: Causal Intervention Verification for Reliable Code Review*. WWW 2026; arXiv:2610.36010, 2026. <https://arxiv.org/abs/2610.36010>

**[61]** Ruoyu Wang, Jierun Chen, Yuxin Jiang, Chaofan Tao, Shaowei Wang, Sidi Yang, Conghao Xiong, Yiming Du, Tiezheng Yu, Kim-Hui Yap, Lifeng Shang, Xiao-Hui Li, Haoli Bai. *LegoReview: Scaling Code Review Data with Verification from Pull Request Histories*. arXiv:2612.00862, 2026. <https://arxiv.org/abs/2612.00862>

**[62]** Leonardo Centellas-Claros, Estefania Pakarati-Cofre, Juan Pablo Sandoval Alcocer, Diego Elias Costa. *Rethinking Training Data for Generating Code Review Comments*. ICSME 2026; arXiv:2607.25851, 2026. <https://arxiv.org/abs/2607.25851>

**[63]** Fang Liu, Simiao Liu, Yinghao Zhu, Xiaoli Lian, Li Zhang. *SecureReviewer: Enhancing Large Language Models for Secure Code Review through Secure-aware Fine-tuning*. ICSE 2026; arXiv:2510.26457, 2026. <https://arxiv.org/abs/2510.26457>

**[64]** Daoan Zhang, Shuo Zhang, Zijian Jin, Jiebo Luo, Shengyu Fu, Elsie Nallipogu. *Sphinx: Benchmarking and Modeling for LLM-Driven Pull Request Review*. arXiv:2601.04252, 2026. <https://arxiv.org/abs/2601.04252>

**[65]** Xunzhu Tang, Kisub Kim, Yewei Song, Cedric Lothritz, Bei Li, Saad Ezzini, Haoye Tian, Jacques Klein, Tegawende F. Bissyande. *CodeAgent: Autonomous Communicative Agents for Code Review*. arXiv:2402.02172, 2024. <https://arxiv.org/abs/2402.02172>

**[66]** Zhenyu Mao, Jialong Li, Dongming Jin, Munan Li, Kenji Tei. *Multi-role Consensus through LLMs Discussions for Vulnerability Detection*. arXiv:2403.14274, 2024. <https://arxiv.org/abs/2403.14274>

**[67]** Yun Peng, Kisub Kim, Linghan Meng, Kui Liu. *iCodeReviewer: Improving Secure Code Review with Mixture of Prompts*. arXiv:2510.12186, 2025. <https://arxiv.org/abs/2510.12186>

**[68]** Shuochuan Li, Dong Wang, Patanamon Thongtanunam, Zan Wang, Jiuqiao Yu, Junjie Chen. *Issue-Oriented Agent-Based Framework for Automated Review Comment Generation*. arXiv:2511.00517, 2025. <https://arxiv.org/abs/2511.00517>

**[69]** Junyi Lu, Lili Jiang, Xiaojia Li, Jianbing Fang, Fengjun Zhang, Li Yang, Chun Zuo. *Towards Practical Defect-Focused Automated Code Review*. ICML 2025; arXiv:2505.17928, 2025. <https://arxiv.org/abs/2505.17928>

**[70]** Eric S. Qiu, Joyce Gill. *Adversarial Review: Structured Disagreement for Grounded Agentic Code Review*. ICML 2026 Workshop on DL4C; arXiv:2608.18167, 2026. <https://arxiv.org/abs/2608.18167>

**[71]** Wachiraphan Charoenwet, Kla Tantithamthavorn, Patanamon Thongtanunam, Hong Yi Lin, Minwoo Jeong, Ming Wu. *Agentic Code Review in the Terminal: A Trajectory-Level Analysis of Behavior, Cost, and Human-Alignment*. arXiv:2607.16740, 2026. <https://arxiv.org/abs/2607.16740>

**[72]** Lo Gullstrand Heander, Markus Borg, Emma Söderberg, Christofer Rydenfält. *CodeHealth Predicts the Token Cost of Agentic Code Review: A Pre-Registered Study of 465 Agent-Authored Pull Requests*. arXiv:2610.21914, 2026. <https://arxiv.org/abs/2610.21914>

**[73]** Zhengfeng Li, Lei Zhang, Xianwei Wu, Zhengqi Zhuang, Yingjie Xu, Boge Wang, Shaofei Zhu, Chuan Wang, Peng Zhao, Xinyu Zheng, Guoping Rong. *OpenCodeReview: Determinism over Non-Determinism for Cost-Effective Agent-Based Code Review*. arXiv:2608.09290, 2026. <https://arxiv.org/abs/2608.09290>

**[74]** Kaushal Bansal. *Philosophical Dispositions as Behavioral Constraints for AI-Assisted Code Review: An Empirical Study*. arXiv:2605.23108, 2026. <https://arxiv.org/abs/2605.23108>

**[75]** Peng Zhang. *RepoReviewer: A Local-First Multi-Agent Architecture for Repository-Level Code Review*. arXiv:2603.16107, 2026. <https://arxiv.org/abs/2603.16107>

**[76]** Hüseyin Özgür Kamalı, Erdem Tuna, Vahid Haratian, Eray Tüzün. *Rethinking Code Review in the Age of AI: A Vision for Agentic Code Review*. arXiv:2605.17548, 2026. <https://arxiv.org/abs/2605.17548>

**[77]** Muhammad Laiq, Ricardo Britto, Muhammad Usman, Nishrith Saini, Deepika Badampudi. *Using Agentic AI for contextualized and multifaceted code review at Ericsson*. PROFES 2026; arXiv:2609.15877, 2026. <https://arxiv.org/abs/2609.15877>

**[78]** Jiawei Li, Hoa Khanh Dam, Iftekhar Ahmed. *When Single Agent Is Enough: Rethinking Multi-Agent Systems for Automated Code Review*. arXiv:2611.23283, 2026. <https://arxiv.org/abs/2611.23283>

**[79]** Mohammad Masudur Rahman, Chanchal K. Roy, Raula G. Kula. *Predicting Usefulness of Code Review Comments using Textual Features and Developer Experience*. MSR 2017, pp. 215–226; arXiv:1807.04485, 2017. <https://arxiv.org/abs/1807.04485>

**[80]** Aurora Papotti, Ranindya Paramitha, Fabio Massacci. *On the acceptance by code reviewers of candidate security patches suggested by Automated Program Repair tools*. arXiv:2209.07211, 2022. <https://arxiv.org/abs/2209.07211>

**[81]** Nivishree Palvannan, Chris Brown. *Suggestion Bot: Analyzing the Impact of Automated Suggested Changes on Code Reviews*. arXiv:2305.06328, 2023. <https://arxiv.org/abs/2305.06328>

**[82]** Manushree Vijayvergiya, Małgorzata Salawa, Ivan Budiselić, Dan Zheng, Pascal Lamblin, Marko Ivanković, Juanjo Carin, Mateusz Lewko, Jovan Andonov, Goran Petrović, Daniel Tarlow, Petros Maniatis, René Just. *AI-Assisted Assessment of Coding Practices in Modern Code Review*. AIware 2024; arXiv:2405.13565, 2024. <https://arxiv.org/abs/2405.13565>

**[83]** Hyungjoo Chae, Taeyoon Kwon, Seungjun Moon, Yongho Song, Dongjin Kang, Kai Tzu-iunn Ong, Beong-woo Kwak, Seonghyeon Bae, Seung-won Hwang, Jinyoung Yeo. *Coffee-Gym: An Environment for Evaluating and Improving Natural Language Feedback on Erroneous Code*. EMNLP 2024; arXiv:2409.19715, 2024. <https://arxiv.org/abs/2409.19715>

**[84]** Rosalia Tufano, Alberto Martin-Lopez, Ahmad Tayeb, Ozren Dabić, Sonia Haiduc, Gabriele Bavota. *Deep Learning-based Code Reviews: A Paradigm Shift or a Double-Edged Sword?*. arXiv:2411.11401, 2024. <https://arxiv.org/abs/2411.11401>

**[85]** Hong Yi Lin, Patanamon Thongtanunam, Christoph Treude, Wachiraphan Charoenwet. *Improving Automated Code Reviews: Learning from Experience*. MSR 2024; arXiv:2402.03777, 2024. <https://arxiv.org/abs/2402.03777>

**[86]** Hong Yi Lin, Patanamon Thongtanunam, Christoph Treude, Michael W. Godfrey, Chunhua Liu, Wachiraphan Charoenwet. *Leveraging Reviewer Experience in Code Review Comment Generation*. ACM TOSEM; arXiv:2409.10959, 2024. <https://arxiv.org/abs/2409.10959>

**[87]** Chandra Maddila, Negar Ghorbani, James Saindon, Parth Thakkar, Vijayaraghavan Murali, Rui Abreu, Jingyue Shen, Brian Zhou, Nachiappan Nagappan, Peter C. Rigby. *AI-Assisted Fixes to Code Review Comments at Scale*. arXiv:2507.13499, 2025. <https://arxiv.org/abs/2507.13499>

**[88]** Umut Cihan, Vahid Haratian, Arda İçöz, Mert Kaan Gül, Ömercan Devran, Emircan Furkan Bayendur, Baykal Mehmet Uçar, Eray Tüzün. *Automated Code Review In Practice*. ICSE 2025, SEIP Track; arXiv:2412.18531, 2025. <https://arxiv.org/abs/2412.18531>

**[89]** Tao Sun, Jian Xu, Yuanpeng Li, Zhao Yan, Ge Zhang, Lintao Xie, Lu Geng, Zheng Wang, Yueyan Chen, Qin Lin, Wenbo Duan, Kaixin Sui. *BitsAI-CR: Automated Code Review via LLM in Practice*. arXiv:2501.15134, 2025. <https://arxiv.org/abs/2501.15134>

**[90]** Manav Nitin Kapadnis, Atharva Naik, Carolyn Rose. *CRScore++: Reinforcement Learning with Verifiable Tool and AI Feedback for Code Review*. arXiv:2506.00296, 2025. <https://arxiv.org/abs/2506.00296>

**[91]** Vishal Khare, Vijay Saini, Deepak Sharma, Anand Kumar, Ankit Rana, Anshul Yadav. *DeputyDev -- AI Powered Developer Assistant: Breaking the Code Review Logjam through Contextual AI to Boost Developer Productivity*. arXiv:2508.09676, 2025. <https://arxiv.org/abs/2508.09676>

**[92]** Adam Alami, Nathan Cassee, Thiago Rocha Silva, Elda Paja, Neil A. Ernst. *Engagement in Code Review: Emotional, Behavioral, and Cognitive Dimensions in Peer vs. LLM Interactions*. arXiv:2512.05309, 2025. <https://arxiv.org/abs/2512.05309>

**[93]** Adam Alami, Neil A. Ernst. *Human and Machine: How Software Engineers Perceive and Engage with AI-Assisted Code Reviews Compared to Their Peers*. CHASE 2025; arXiv:2501.02092, 2025. <https://arxiv.org/abs/2501.02092>

**[94]** Oussama Ben Sghaier, Rosalia Tufano, Gabriele Bavota, Houari Sahraoui. *Leveraging Reward Models for Guiding Code Review Comment Generation*. arXiv:2506.04464, 2025. <https://arxiv.org/abs/2506.04464>

**[95]** Shamse Tasnim Cynthia, Ratnadira Widyasari, Banani Roy, Ting Zhang, David Lo. *"Go Home Copilot, You're Drunk": Understanding Developer Responses to Agent-Generated Code Review Comments*. arXiv:2607.21997, 2026. <https://arxiv.org/abs/2607.21997>

**[96]** Chris Adams, Arjun Singh Banga, Parveen Bansal, Souvik Bhattacharya, Payal Bhuptani, Rujin Cao, Pedro Canahuati, Nate Cook, Brian Ellis, Prabhakar Goyal, Gurinder Grewal, Tianyu He, Matt Labunka, Alex Manners, David Molnar, Ging Cee Ng, Vishal Parekh, Jiefu Pei, Frederic Sagnes, James Saindon, Will Shackleton, Sid Sidhu, Gursharan Singh, Karthik Chengayan Sridhar, Matt Steiner, Pratibha Udmalpet, Sean Xia, Stacey Yan, Audris Mockus, Peter Rigby, Nachiappan Nagappan. *Automating Low-Risk Code Review at Meta: RADAR, Risk Calibration, and Review Efficiency*. arXiv:2605.30208, 2026. <https://arxiv.org/abs/2605.30208>

**[97]** Yongda Yu, Lei Zhang, Xinxin Guo, Minghui Yu, Zhengqi Zhuang, Guoping Rong, Haifeng Shen, Zhengfeng Li, Boge Wang, Guoan Zhang, Bangyu Xiang, Xiaobin Xu. *ConceptRM: The Quest to Mitigate Alert Fatigue through Consensus-Based Purity-Driven Data Cleaning for Reflection Modelling*. arXiv:2602.20166, 2026. <https://arxiv.org/abs/2602.20166>

**[98]** Zhenhan Gao, Marvin Muñoz Barón, Umm-e Habiba, Daniel Graziotin, Stefan Wagner. *Evaluating the Impact of Explainable AI on Trust in AI-Assisted Code Review*. PACMSE, ISSTA 2026; arXiv:2607.24601, 2026. <https://arxiv.org/abs/2607.24601>

**[99]** Hong Yi Lin, Mingzhao Liang, Patanamon Thongtanunam, Kla Tantithamthavorn. *Is Agentic Code Review Helpful? Mining Developers' Feedback to CodeRabbit Reviews in the Wild*. arXiv:2607.03316, 2026. <https://arxiv.org/abs/2607.03316>

**[100]** Kla Tantithamthavorn, Yaotian Zou, Andy Wong, Michael Gupta, Zhe Wang, Mike Buller, Ryan Jiang, Matthew Watson, Minwoo Jeong, Kun Chen, Ming Wu. *RovoDev Code Reviewer: A Large-Scale Online Evaluation of LLM-based Code Review Automation at Atlassian*. ICSE 2026, SEIP Track; arXiv:2601.01129, 2026. <https://arxiv.org/abs/2601.01129>

**[101]** Ranim Khojah, Francisco Gomes de Oliveira Neto, Mazen Mohamad, Julian Frattini, Philipp Leitner. *Same Scrutiny, More Time: Eye Tracking Insights into Reviewing LLM-Labelled Code*. ASE 2026; arXiv:2606.26505, 2026. <https://arxiv.org/abs/2606.26505>

**[102]** Kushan Mehta, Andrew Swerdlow, Sepideh Setayeshfar, David Rahn. *Scaling Engineering Judgment at Roblox: Building Safe Autonomy into AI Code Review*. arXiv:2612.17494, 2026. <https://arxiv.org/abs/2612.17494>

**[103]** Lo Gullstrand Heander, Agnia Sergeyuk, Ilya Zakharov, Emma Söderberg, Nikita Mukhortov. *Trust-Calibrated Code Review: A Participatory Design Study of Review Workflows for LLM-Generated Multi-File Changes*. arXiv:2606.01969, 2026. <https://arxiv.org/abs/2606.01969>

**[104]** Veli Karakaya, Utku Boran Torun, Baykal Mehmet Uçar, Eray Tüzün. *Understanding the Limits of Automated Evaluation for Code Review Bots in Practice*. EASE 2026; arXiv:2604.24525, 2026. <https://arxiv.org/abs/2604.24525>

**[105]** Xiaoping Yu, Jirat Pasuksmit, Patanamon Thongtanunam, Minwoo Jeong, Ming Wu. *From Open Source to Industry: An Experience Report on Actionability Prediction for Agentic Code Reviews*. ICSE 2027, SEIP Track; arXiv:2612.24188, 2027. <https://arxiv.org/abs/2612.24188>

**[106]** Alberto Bacchelli, Christian Bird. *Expectations, outcomes, and challenges of modern code review*. ICSE 2013, 2013. <http://sback.it/publications/icse2013.pdf>

**[107]** Rajshakhar Paul, Asif Kamal Turzo, Amiangshu Bosu. *Why Security Defects Go Unnoticed during Code Reviews? A Case-Control Study of the Chromium OS Project*. ICSE 2021; arXiv:2102.06909, 2021. <https://arxiv.org/abs/2102.06909>

**[108]** Ratnadira Widyasari, Ting Zhang, Abir Bouraffa, Walid Maalej, David Lo. *Explaining Explanation: An Empirical Study on Explanation in Code Reviews*. arXiv:2311.09020, 2023. <https://arxiv.org/abs/2311.09020>

**[109]** Sharif Ahmed, Nasir U. Eisty. *Exploring the Advances in Identifying Useful Code Review Comments*. ESEM 2023; arXiv:2307.00692, 2023. <https://arxiv.org/abs/2307.00692>

**[110]** Xin Zhou, Kisub Kim, Bowen Xu, DongGyun Han, Junda He, David Lo. *Generation-based Code Review Automation: How Far Are We?*. ICPC 2023; arXiv:2303.07221, 2023. <https://arxiv.org/abs/2303.07221>

**[111]** Jiaxin Yu, Liming Fu, Peng Liang, Amjed Tahir, Mojtaba Shahin. *Security Defect Detection via Code Review: A Study of the OpenStack and Qt Communities*. ESEM 2023; arXiv:2307.02326, 2023. <https://arxiv.org/abs/2307.02326>

**[112]** Asif Kamal Turzo, Fahim Faysal, Ovi Poddar, Jaydeb Sarker, Anindya Iqbal, Amiangshu Bosu. *Towards Automated Classification of Code Review Feedback to Support Analytics*. ESEM 2023; arXiv:2307.03852, 2023. <https://arxiv.org/abs/2307.03852>

**[113]** Zezhou Yang, Cuiyun Gao, Zhaoqiang Guo, Zhenhao Li, Kui Liu, Xin Xia, Yuming Zhou. *A Roadmap on Modern Code Review: Challenges and Opportunities*. ACM TOSEM; arXiv:2405.18216, 2024. <https://arxiv.org/abs/2405.18216>

**[114]** Doriane Olewicki, Sarra Habchi, Bram Adams. *An Empirical Study on Code Review Activity Prediction and Its Impact in Practice*. FSE 2024; arXiv:2404.10703, 2024. <https://arxiv.org/abs/2404.10703>

**[115]** Rosalia Tufano, Ozren Dabić, Antonio Mastropaolo, Matteo Ciniselli, Gabriele Bavota. *Code Review Automation: Strengths and Weaknesses of the State of the Art*. arXiv:2401.05136, 2024. <https://arxiv.org/abs/2401.05136>

**[116]** Atharva Naik, Marcus Alenius, Daniel Fried, Carolyn Rose. *CRScore: Grounding Automated Evaluation of Code Review Comments in Code Claims and Smells*. arXiv:2409.19801, 2024. <https://arxiv.org/abs/2409.19801>

**[117]** Yongda Yu, Lei Zhang, Guoping Rong, Haifeng Shen, Jiahao Zhang, Haoxiang Yan, Guohao Shi, Dong Shao, Ruiqi Pan, Yuan Li, Qiushi Wang, Zhao Tian. *Distilling Desired Comments for Enhanced Code Review with Large Language Models*. arXiv:2412.20340, 2024. <https://arxiv.org/abs/2412.20340>

**[118]** Yegor Denisov-Blanch, Igor Ciobanu, Simon Obstbaum, Michal Kosinski. *Predicting Expert Evaluations in Software Code Reviews*. arXiv:2409.15152, 2024. <https://arxiv.org/abs/2409.15152>

**[119]** Yoseph Berhanu Alebachew, Minhyuk Ko, Chris Brown. *Are We on the Same Page? Examining Developer Perception Alignment in Open Source Code Reviews*. arXiv:2504.18407, 2025. <https://arxiv.org/abs/2504.18407>

**[120]** Rosalia Tufano, Gabriele Bavota. *Automating Code Review: A Systematic Literature Review*. arXiv:2503.09510, 2025. <https://arxiv.org/abs/2503.09510>

**[121]** Ruida Hu, Xinchen Wang, Xin-Cheng Wen, Zhao Zhang, Bo Jiang, Pengfei Gao, Chao Peng, Cuiyun Gao. *Benchmarking LLMs for Fine-Grained Code Review with Enriched Context in Practice*. arXiv:2511.07017, 2025. <https://arxiv.org/abs/2511.07017>

**[122]** Lo Gullstrand Heander, Emma Söderberg, Christofer Rydenfält. *Code Review as Decision-Making -- Building a Cognitive Model from the Questions Asked During Code Review*. arXiv:2507.09637, 2025. <https://arxiv.org/abs/2507.09637>

**[123]** Hanyang Guo, Xunjin Zheng, Zihan Liao, Hang Yu, Peng DI, Ziyin Zhang, Hong-Ning Dai. *CodeFuse-CR-Bench: A Comprehensiveness-aware Benchmark for End-to-End Code Review Evaluation in Python Projects*. arXiv:2509.14856, 2025. <https://arxiv.org/abs/2509.14856>

**[124]** Hong Yi Lin, Chunhua Liu, Haoyu Gao, Patanamon Thongtanunam, Christoph Treude. *CodeReviewQA: The Code Review Comprehension Assessment for Large Language Models*. Findings of ACL 2025; arXiv:2503.16167, 2025. <https://arxiv.org/abs/2503.16167>

**[125]** Yanjie Jiang, Hui Liu, Tianyi Chen, Fu Fan, Chunhao Dong, Kui Liu, Lu Zhang. *Deep Assessment of Code Review Generation Approaches: Beyond Lexical Similarity*. arXiv:2501.05176, 2025. <https://arxiv.org/abs/2501.05176>

**[126]** Junyi Lu, Xiaojia Li, Zihan Hua, Lei Yu, Shiqi Cheng, Li Yang, Fengjun Zhang, Chun Zuo. *DeepCRCEval: Revisiting the Evaluation of Code Review Comment Generation*. FASE 2025; arXiv:2412.18291, 2025. <https://arxiv.org/abs/2412.18291>

**[127]** Umut Cihan, Arda İçöz, Vahid Haratian, Eray Tüzün. *Evaluating Large Language Models for Code Review*. arXiv:2505.20206, 2025. <https://arxiv.org/abs/2505.20206>

**[128]** Linh Nguyen, Chunhua Liu, Hong Yi Lin, Patanamon Thongtanunam. *Exploring the Potential of Large Language Models in Fine-Grained Review Comment Classification*. SCAM 2025; arXiv:2508.09832, 2025. <https://arxiv.org/abs/2508.09832>

**[129]** Chunhua Liu, Hong Yi Lin, Patanamon Thongtanunam. *Hallucinations in Code Change to Natural Language Generation: Prevalence and Evaluation of Detection Metrics*. arXiv:2508.08661, 2025. <https://arxiv.org/abs/2508.08661>

**[130]** Oussama Ben Sghaier, Martin Weyssow, Houari Sahraoui. *Harnessing Large Language Models for Curated Code Reviews*. arXiv:2502.03425, 2025. <https://arxiv.org/abs/2502.03425>

**[131]** Sharif Ahmed, Nasir U. Eisty. *Hold On! Is My Feedback Useful? Evaluating the Usefulness of Code Review Comments*. Empirical Software Engineering; arXiv:2501.06738, 2025. <https://arxiv.org/abs/2501.06738>

**[132]** Leonardo Centellas-Claros, Juan J. Alonso-Lecaros, Juan Pablo Sandoval Alcocer, Andres Neyem. *Improving Automated Secure Code Reviews: A Synthetic Dataset for Code Vulnerability Flaws*. MSR 2025, Registered Reports; arXiv:2504.16310, 2025. <https://arxiv.org/abs/2504.16310>

**[133]** Eugene Klishevich, Yegor Denisov-Blanch, Simon Obstbaum, Igor Ciobanu, Michal Kosinski. *Measuring Determinism in Large Language Models for Software Code Review*. arXiv:2502.20747, 2025. <https://arxiv.org/abs/2502.20747>

**[134]** Daniel Ogenrwot, John Businge. *PatchTrack: A Comprehensive Analysis of ChatGPT's Influence on Pull Request Outcomes*. arXiv:2505.07700, 2025. <https://arxiv.org/abs/2505.07700>

**[135]** Robert Heumüller, Frank Ortmeier. *Previously on... Automating Code Review*. arXiv:2508.18003, 2025. <https://arxiv.org/abs/2508.18003>

**[136]** Zhengran Zeng, Ruikai Shi, Keke Han, Yixin Li, Kaicheng Sun, Yidong Wang, Zhuohao Yu, Rui Xie, Wei Ye, Shikun Zhang. *SWR-Bench: Assessing LLM Performance in Real-World Code Review Comment Generation*. arXiv:2509.01494, 2025. <https://arxiv.org/abs/2509.01494>

**[137]** Antonio Collante, Samuel Abedu, SayedHassan Khatoonabadi, Ahmad Abdellatif, Ebube Alor, Emad Shihab. *The Impact of Large Language Models (LLMs) on Code Review Process*. arXiv:2508.11034, 2025. <https://arxiv.org/abs/2508.11034>

**[138]** Chunhua Liu, Hong Yi Lin, Patanamon Thongtanunam. *Too Noisy To Learn: Enhancing Data Quality for Code Review Comment Generation*. MSR 2025; arXiv:2502.02757, 2025. <https://arxiv.org/abs/2502.02757>

**[139]** Saul Goldman, Hong Yi Lin, Jirat Pasuksmit, Patanamon Thongtanunam, Kla Tantithamthavorn, Zhe Wang, Ray Zhang, Ali Behnaz, Fan Jiang, Michael Siers, Ryan Jiang, Mike Buller, Minwoo Jeong, Ming Wu. *What Types of Code Review Comments Do Developers Most Frequently Resolve?*. ASE 2025; arXiv:2510.05450, 2025. <https://arxiv.org/abs/2510.05450>

**[140]** Chenyang Yang, Hao He, Ti-Chung Cheng, Jenna Butler, Emerson Murphy-Hill, Carmen Badea, Christian Bird. *(When) Should a Software Factory be Lights-off? Benchmarking Code Review Agents on Bug Detection*. arXiv:2610.13668, 2026. <https://arxiv.org/abs/2610.13668>

**[141]** Taufiqul Islam Khan, Shaowei Wang, Haoxiang Zhang, Tse-Hsun Chen. *A Survey of Code Review Benchmarks and Evaluation Practices in Pre-LLM and LLM Era*. Empirical Software Engineering; arXiv:2602.13377, 2026. <https://arxiv.org/abs/2602.13377>

**[142]** Lei Zhang, Yongda Yu, Minghui Yu, Xinxin Guo, Zhengqi Zhuang, Guoping Rong, Dong Shao, Haifeng Shen, Hongyu Kuang, Zhengfeng Li, Boge Wang, Guoan Zhang, Bangyu Xiang, Xiaobin Xu. *AACR-Bench: Evaluating Automatic Code Review with Holistic Repository-Level Context*. arXiv:2601.19494, 2026. <https://arxiv.org/abs/2601.19494>

**[143]** Zixuan Wu, Cristina Nita-Rotaru. *ALIBI: Adaptive Agentic Attacks on LLM-Based Vulnerability Detectors via Adversarial Code Comments*. arXiv:2607.24964, 2026. <https://arxiv.org/abs/2607.24964>

**[144]** Haolin Jin, Huaming Chen. *Are LLMs Reliable Code Reviewers? Systematic Overcorrection in Requirement Conformance Judgement*. arXiv:2603.00539, 2026. <https://arxiv.org/abs/2603.00539>

**[145]** Bo Xiong, Chaoran Cai, Zongen Ren, Kaipeng Xiong, Chong Wang, Peng Liang. *Assessing Language Models for Salient Class Identification*. arXiv:2606.21629, 2026. <https://arxiv.org/abs/2606.21629>

**[146]** Semih Çağlar, Şükrü Eren Gökırmak, Eray Tüzün. *Automated Classification of Human Code Review Comments with Large Language Models*. EASE 2026; arXiv:2604.23667, 2026. <https://arxiv.org/abs/2604.23667>

**[147]** Adam Shakhabov. *Autonomous Code Review: Hidden-Test Results on GitHub Issues*. arXiv:2611.10098, 2026. <https://arxiv.org/abs/2611.10098>

**[148]** Oussama Ben Sghaier, Martin Weyssow, Houari Sahraoui. *Balancing Usefulness and Naturalness: An LLM-based Curation Pipeline for Code Review Comments*. arXiv:2607.09524, 2026. <https://arxiv.org/abs/2607.09524>

**[149]** Shivam Pankaj Kumar, Swati Bararia, Kislay Raj. *Bigger Isn't Always Better: A Comparative Evaluation of LLMs for Automated Code Review*. arXiv:2606.15689, 2026. <https://arxiv.org/abs/2606.15689>

**[150]** Scott Thornton. *Can Adversarial Code Comments Fool AI Security Reviewers -- Large-Scale Empirical Study of Comment-Based Attacks and Defenses Against LLM Code Analysis*. arXiv:2602.16741, 2026. <https://arxiv.org/abs/2602.16741>

**[151]** Yihan Yang, Chenyuan Yang, Zijie Zhao, Anh Nguyen Hoang, Ziqi Zhang, Weidong Wang, Zhiheng Lyu, Lingming Zhang. *Can Agentic Code Review Catch Vulnerabilities Before They Are Merged?*. arXiv:2610.33509, 2026. <https://arxiv.org/abs/2610.33509>

**[152]** Yuntong Zhang, Zhiyuan Pan, Imam Nur Bani Yusuf, Haifeng Ruan, Ridwan Shariffdeen, Abhik Roychoudhury. *Code Review Agent Benchmark*. arXiv:2603.23448, 2026. <https://arxiv.org/abs/2603.23448>

**[153]** Şükrü Eren Gökırmak, Semih Çağlar, Eray Tüzün. *Code Review Comment Smells: Bridging Context-Aware LLM Classification and Practitioner Perspectives*. arXiv:2612.37066, 2026. <https://arxiv.org/abs/2612.37066>

**[154]** Rosalia Tufano. *Code Review is a Conversation: Toward Conversational AI Review Assistants*. ICSME 2026, Visions and Emerging Results Track; arXiv:2607.22095, 2026. <https://arxiv.org/abs/2607.22095>

**[155]** Kristen Pereira, Neelabh Sinha, Rajat Ghosh, Debojyoti Dutta. *CR-Bench-v2: Evaluating the Real-World Utility of AI Code Review Agents*. arXiv:2611.02566, 2026. <https://arxiv.org/abs/2611.02566>

**[156]** Kristen Pereira, Neelabh Sinha, Rajat Ghosh, Debojyoti Dutta. *CR-Bench: Evaluating the Real-World Utility of AI Code Review Agents*. arXiv:2603.11078, 2026. <https://arxiv.org/abs/2603.11078>

**[157]** Chenyuan Yang, Hwiwon Lee, Jongseong Kim, Yihan Yang, Dongjun Kim, Yinfang Chen, Lingming Zhang. *CyberDual: AI Attackers versus AI Code Reviewers in Real Software Maintenance*. arXiv:2610.34435, 2026. <https://arxiv.org/abs/2610.34435>

**[158]** Utku Boran Torun, Veli Karakaya, Ali Babar, Eray Tüzün. *Evaluation of LLM-Based Software Engineering Tools: Practices, Challenges, and Future Directions*. EASE 2026; arXiv:2604.24621, 2026. <https://arxiv.org/abs/2604.24621>

**[159]** Taufiqul Islam Khan, Shaowei Wang, Haoxiang Zhang, Muhammad Asaduzzaman. *FineCR: A Fine-Grained Benchmark for Evaluating LLMs on Raising Code Review and its Resolution*. arXiv:2612.01019, 2026. <https://arxiv.org/abs/2612.01019>

**[160]** Viet Hoang Luu, Amirmohammad Pasdar, Wachiraphan Charoenwet, Toby Murray, Shaanan Cohney, Van-Thuan Pham. *Following Dragons: Code Review-Guided Fuzzing*. arXiv:2602.10487, 2026. <https://arxiv.org/abs/2602.10487>

**[161]** Kowshik Chowdhury, Dipayan Banik, K M Ferdous, Shazibul Islam Shamim. *From Industry Claims to Empirical Reality: An Empirical Study of Code Review Agents in Pull Requests*. MSR 2026; arXiv:2604.03196, 2026. <https://arxiv.org/abs/2604.03196>

**[162]** Dewu Zheng, Yanlin Wang, Xiwen Wang, Kefeng Duan, Hongyu Zhang, Xilin Liu, Yuchi Ma, Zibin Zheng. *From Static to Dynamic: Benchmarking Real-World Code Review with MCR-Bench*. ISSTA 2026; arXiv:2608.27442, 2026. <https://arxiv.org/abs/2608.27442>

**[163]** Lynn Janzen, Üveys Eroglu, Dorothea Kolossa, Pia Knöferle, Sebastian Möller, Vera Schmitt, Veronika Solopova. *Gendered Prompting and LLM Code Review: How Gender Cues in the Prompt Shape Code Quality and Evaluation*. arXiv:2603.24359, 2026. <https://arxiv.org/abs/2603.24359>

**[164]** Peiyang Liu, Liang Wang, Nan Yang, Furu Wei, Xi Wang, Wei Ye. *GoodCodeBench: Evaluating Repository-Level Maintainability Agents from Real Code Reviews*. arXiv:2612.07307, 2026. <https://arxiv.org/abs/2612.07307>

**[165]** Kla Tantithamthavorn, Hong Yi Lin, Patanamon Thongtanunam, Wachiraphan Charoenwet, Minwoo Jeong, Ming Wu. *HalluJudge: A Reference-Free Hallucination Detection for Context Misalignment in Code Review Automation*. FSE 2026, Industry Track; arXiv:2601.19072, 2026. <https://arxiv.org/abs/2601.19072>

**[166]** Zax Shen, Hanling Zhang, Wenhui Zhang, Zixu Wang. *More Effort or a Different Model? How AI Code Reviewers Handle Plausible-but-Wrong Patches*. arXiv:2611.33639, 2026. <https://arxiv.org/abs/2611.33639>

**[167]** Hua Yang, Aditya Bhardwaj, Shidong Pan, Bowen Xu. *PrivacyPR: A Dataset of Real-World Privacy Fixes for Benchmarking Privacy-Aware Code Review*. arXiv:2611.18293, 2026. <https://arxiv.org/abs/2611.18293>

**[168]** Michael Dorner, Andreas Bauer, Darja Šmite, Lukas Thode, Daniel Mendez, Ricardo Britto, Stephan Lukasczyk, Ehsan Zabardast, Michael Kormann. *Quo Vadis, Code Review? Exploring the Future of Code Review*. EASE 2026; arXiv:2508.06879, 2026. <https://arxiv.org/abs/2508.06879>

**[169]** Zixiao Zhao, Yanjie Jiang, Hui Liu, Kui Liu, Lu Zhang. *SeRe: A Security-Related Code Review Dataset Aligned with Real-World Review Activities*. ICSE 2026; arXiv:2601.01042, 2026. <https://arxiv.org/abs/2601.01042>

**[170]** Giuseppe Crupi, Rosalia Tufano, Gabriele Bavota. *Studying Quality Improvements Recommended via Manual and Automated Code Review*. ICPC 2026; arXiv:2602.11925, 2026. <https://arxiv.org/abs/2602.11925>

**[171]** Deepak Kumar. *SWE-PRBench: Benchmarking AI Code Review Quality Against Pull Request Feedback*. arXiv:2603.26130, 2026. <https://arxiv.org/abs/2603.26130>

**[172]** Christo Zietsman. *The Specification as Quality Gate: Three Hypotheses on AI-Assisted Code Review*. arXiv:2603.25773, 2026. <https://arxiv.org/abs/2603.25773>

**[173]** Shir Bernstein, David Beste, Daniel Ayzenshteyn, Lea Schonherr, Yisroel Mirsky. *Trust Me, I Know This Function: Hijacking LLM Static Analysis using Bias*. NDSS 2026; arXiv:2508.17361, 2026. <https://arxiv.org/abs/2508.17361>

**[174]** Md. Asif Haider, Thomas Zimmermann. *Understanding Dominant Themes in Reviewing Agentic AI-authored Code*. arXiv:2601.19287, 2026. <https://arxiv.org/abs/2601.19287>

**[175]** Md Niaz Morshed, Jeffrey C. Carver. *Use of Peer Code Review to Identify Potential Security Vulnerabilities in Open Source Software: A Systematic Literature Review*. arXiv:2611.18568, 2026. <https://arxiv.org/abs/2611.18568>

**[176]** Xinhao Song, Xiaofei Yin, Yuxuan Xiao, Ji He, Lijun Li, Yan Teng, Gongshen Liu, Huijia Zhu, Jie Li. *VeilPRBench: Can Code Review Agents Catch Vulnerabilities in Pull Requests That Resolve Real Issues?*. arXiv:2612.05271, 2026. <https://arxiv.org/abs/2612.05271>

**[177]** Sungjin Kwon. *We Fixed the Scorer First, and Cluster Correction Killed Our Own Planted-Defect Result in AI Code Review*. arXiv:2611.21635, 2026. <https://arxiv.org/abs/2611.21635>

**[178]** Sabry E. Farrag. *What Do Explanations and Fixes Add to LLM Code Review? A Replication on Audited Benchmarks*. arXiv:2611.39209, 2026. <https://arxiv.org/abs/2611.39209>

**[179]** Rasvik Kudum, Max Corbett, Hitansh Paliwal, Romaisa Fatima, Thomas Jiralerspong, Sneheel Sarangi. *When Policies Change Probabilities: Modular Decision-Making for LLM Code Review*. arXiv:2608.02677, 2026. <https://arxiv.org/abs/2608.02677>

**[180]** Yue Pan, Jiawei Li, Ziyuan Zhang, Xiangxin Zhao, He Ye. *CRJudgeBench: Can AI Detect Plausible but Invalid Code Reviews?*. arXiv:2609.37216, 2027. <https://arxiv.org/abs/2609.37216>

**[181]** Suzhen Zhong, Shayan Noei, Bram Adams, Ying Zou. *From Human-Centric to Agentic Code Review: The Impact of Different Generations of Generative AI Technology on Review Quality*. ICSE 2027; arXiv:2607.13196, 2027. <https://arxiv.org/abs/2607.13196>

**[182]** Georgios Alexopoulos, Nikolaos Alexopoulos, Diomidis Spinellis, Dimitris Mitropoulos. *When AI Agrees Too Much: Manipulating Automated Code Review via Bias Injection*. ICSE 2027; arXiv:2603.18740, 2027. <https://arxiv.org/abs/2603.18740>
