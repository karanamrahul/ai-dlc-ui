# Reviewing Public NSS and Linux Networking Code: Layout, Source Checks, and What Would Be Required to Measure Review Accuracy

Research paper. 24 December 2026. Every figure and citation below is taken from the evidence files listed in the methods note. This paper reports no review-accuracy percentage. It does not claim that every Linux networking module, or every public NSS branch, was source-reviewed.

## Abstract

A code-review agent aimed at public Networking Subsystem (NSS) drivers and Linux kernel networking has to work on trees whose public layout is large, whose default branches are often stale migration heads, and whose packet path depends on descriptor rings, `sk_buff` lifetime, and kernel versions the driver source itself names. Public studies of human review show that defect comments are a minority of review comments, that unfamiliar code takes longer, and that security defects needing wider context are often missed. Published machine-learning reviewers show limited exact match to human comments, low acceptance in live studies, and high hallucination or false-positive rates on benchmarks. Feedback loops that do improve a deployed system use sparse thumbs, sampled precision labels, and outcome proxies that the same papers say are incomplete.

The source work recorded here cloned public trees, listed directories, ran `checkpatch.pl`, built a mainline Linux `defconfig` kernel, attempted out-of-tree NSS builds against that kernel, and ran a subset of `tools/testing/selftests/net` on the host kernel. Those checks produced style counts, build exit codes, and selftest results. They did not produce a labeled review set, a human accept/reject judgment of review comments, or an accuracy score. NeoSigma and RELAI are general agent-evaluation products. Neither publishes a review-comment benchmark, and neither was run on Linux or NSS. Measuring review accuracy would require a SHA-pinned corpus, a written rubric, independent human labels, and a scoring procedure that keeps style, functional defects, and comment usefulness separate.

## 1. The problem

Kernel networking review is public, slow to automate, and easy to measure with the wrong unit. Linux documentation says patches should be checked with `scripts/checkpatch.pl`, and the same documentation calls checkpatch a guide rather than a replacement for human judgment, and says the script is not always right [1][2]. Netdev review covers `net/` and `drivers/net`, expects public discussion, and asks driver fixes to say which hardware was used [3]. A `Reviewed-by` tag is an opinion that a technical review found no known serious issue, not a warranty [1].

Human studies at Microsoft found defect comments to be a minority of the sample. In Bacchelli and Bird’s classification of 570 comments, code improvements were 165 comments (29%) and defect comments were 78 (14%); of those defect comments, 65 were logical issues [4]. Czerwonka, Greiler, and Tilford wrote that only about 15% of reviewer comments indicate a possible defect, while feedback related to long-term maintainability comprises at least 50% [5]. Mäntylä and Lassenius reported that 75 percent of defects found in review do not affect visible functionality; industrial reviews in their table were 71.1% evolvability defects, 21.4% functional defects, and 7.5% false positives [6]. An automated reviewer scored on “did it find bugs” is therefore being scored on a task that human review itself does not treat as the majority of comments.

Familiarity changes the comments. In the Bacchelli and Bird survey, 798 of 873 programmers (91%) said reviewing unfamiliar files takes longer, and 716 (82%) said reviewers familiar with the changed files give different feedback [4]. Bosu, Greiler, and Bird, using a classifier whose reported precision and recall were between 85% and 90%, found overall usefulness density of 65.5%, and found reviewers who had reviewed a file before almost twice as useful (65%–71%) as first-time reviewers of that file (32%–37%) [7]. Those usefulness percentages are classifier outputs. Paul, Turzo, and Bosu found that, in Chromium OS reviews, improper input validation was undetected in about 88% of 72 occurrences, while no uses of dangerous functions such as `strcpy` escaped review in their sample [8]. A local style check and a lifetime check that needs wider context are different tasks.

Public NSS driver trees add a second problem. The core driver `nss-drv` is public on CodeLinaro, and a lore.kernel.org search for `nss-drv` returns a 2015 `nss-gmac` discussion rather than a review thread for the core driver [9]. Mainline `drivers/net/ethernet/qualcomm/` contains `emac`, `ppe`, QCA7000 files, and `rmnet`, and does not contain `nss-drv`, `nss-dp`, or `nss-gmac` [9][10]. A reviewer, human or automated, has to choose a branch, a SoC Makefile path, and a kernel version before a comment about skb reuse or PPE mapping is even well formed.

The evaluation problem is separate from the reading problem. No review-accuracy experiment was run on these trees [11]. Published tools that people might reach for, including NeoSigma and RELAI, do not ship a Linux or NSS comment scorer [12]. The rest of this paper separates what the public trees contain, what source reads actually recorded, what the measured checks did and did not show, and what a later accuracy study would still need.

## 2. Public NSS and Linux layout

### 2.1 Linux networking layout at one commit

The Linux checkout used for layout and for the kernel build was `https://github.com/torvalds/linux.git` at commit `19ccdec18fd37b0d8444f1eccf231f2e344450a2`. The top-level Makefile at that commit reports `VERSION = 7`, `PATCHLEVEL = 4`, `SUBLEVEL = 0` [10][11]. A one-level listing of that checkout counted 67 directories and 7 files under `net/`, and 31 directories and 33 files under `drivers/net/` [10]. Before the kernel build, `net/` held 1762 `.c`/`.h` files and `drivers/net/` held 6304 [11].

Those counts are inventory. The source-review note opened a smaller set: `net/core`, `net/ethernet`, `net/ipv4`, `net/ipv6`, `net/bridge`, `net/8021q`, `net/sched`, `net/xdp`, `drivers/net/ethernet/qualcomm` and its `ppe`, `emac`, and `rmnet` subdirectories, plus one documentation block in `drivers/net/ipa` [13]. Other directories, including `net/netfilter`, `net/bluetooth`, `net/wireless`, `drivers/net/usb`, and `drivers/net/wireless`, were listed and not opened for that review. Vendor directories under `drivers/net/ethernet/` other than `qualcomm` were not reviewed [13]. Passing every `.c` and `.h` file under `net/` and `drivers/net/` to checkpatch is not the same as reading those modules.

Mainline PPE is related hardware and is not `nss-drv`. The in-tree Kconfig says `QCOM_PPE` supports the packet process engine on IPQ SoCs, including Ethernet MACs, EDMA, and a switch core, and that the module is `qcom-ppe` [9][13]. Driver documentation names IPQ9574 and IPQ5424 and says a received packet on a PPE MAC port can be forwarded to another PPE MAC port or to the host through EDMA [9]. The `ppe` Makefile in the reviewed checkout builds `qcom-ppe.o` from `ppe.o`, `ppe_config.o`, and `ppe_debugfs.o` [13].

### 2.2 Public NSS trees, and why the default branch is the wrong default for review

The public CodeLinaro project `clo/qsdk/oss/lklm/nss-drv` is visible as public. Its GitLab default branch is `caf_migration/11.4.0.5.r3` [9][14]. Sibling public projects in the same group include `nss-dp`, `nss-clients`, `qca-nss-ecm`, `nss-ppe`, `nss-gmac`, `qca-ssdk`, `qca-edma`, and `shortcut-fe` [9]. Project descriptions on the API records that were opened were empty, and the `nss-drv` README URL was null [9].

A branch inventory run on 24 December 2026 queried 27 CodeLinaro NSS URLs with `git ls-remote --heads`. Every remote exited 0. The inventory counted 3584 heads. It did not clone those branches and does not claim source review of any listed branch [15]. Branch counts for the trees most often discussed below were: `nss-drv` 360, `nss-clients` 297, `nss-dp` 201, `nss-gmac` 317, `nss-ppe` 312, and `qca-nss-ecm` 361. Five of the 27 remotes returned no heads: `nss-debug`, `nss-riscv`, `nss-userspace`, `qca-nss-dscpstats`, and `qsdk-lklm-nss-drv` [15].

Default-branch SHAs and QSDK SHAs are different commits. They are listed separately here.

**Default branches used by the earlier clones** (`git ls-remote` and the checkout records agree on these tips) [14][15][16]:

| Project | Default branch | SHA |
| --- | --- | --- |
| `nss-drv` | `caf_migration/11.4.0.5.r3` | `60eaf5c50118a04a25a97dc85c51ae04f70ed2cd` |
| `nss-dp` | `caf_migration/11.4.0.5.r3` | `db3eb5dd015c782491f316c3049302107ca52a8b` |
| `nss-clients` | `caf_migration/11.4.0.5.r3` | `b24e15dbd8ff0a46c25fd0b58693cd6203114484` |
| `qca-nss-ecm` | `caf_migration/11.4.0.5.r3` | `9b1b394c180c70b11455392d29b5bf631d1fd281` |
| `nss-ppe` | `caf_migration/11.4.0.5.r3` | `b24e15dbd8ff0a46c25fd0b58693cd6203114484` |
| `nss-gmac` | `caf_migration/11.4.0.5.r3` | `a550810922de3be4bbc1234d9945d5f5eeed2ea9` |

The `nss-ppe` default branch resolves to the same commit as the `nss-clients` default branch. The GitLab file API for `nss-ppe` `Makefile` on that ref returns `# Makefile for the clients using the NSS driver`. A clone of the advertised default branch of `nss-ppe` does not yield the PPE tree [16][17]. The default-branch `nss-drv` tip commit is dated 1 March 2021 and is titled `[qca-nss-drv] Fix NSS_WIFI_VDEV_EXT_MODE_MESH_LINK` [14].

**QSDK 12.5**, cloned and source-reviewed for `nss-drv` and for five sibling trees [17][18]:

| Project | Ref | SHA |
| --- | --- | --- |
| `nss-drv` | `NHSS.QSDK.12.5` | `53a0dc122ec7dc098ba7057147be3916f17de197` |
| `nss-dp` | `NHSS.QSDK.12.5` | `1145ac46a0c0c63170d2973949c398300aad5b93` |
| `nss-clients` | `NHSS.QSDK.12.5` | `1bcef1647804d08e3d00b6f651086878786494e0` |
| `qca-nss-ecm` | `NHSS.QSDK.12.5` | `30fbfa493d700270ac6c14685290f340b6ead28c` |
| `nss-ppe` | `NHSS.QSDK.12.5` | `5b47e840a5e2d927bcfdd40183afbd5b33aca209` |
| `nss-gmac` | `NHSS.QSDK.12.5` | `171767947467662f2407d0cfff26dfb136c3fb4a` |

The branch inventory records the same `nss-drv` 12.5 SHA [15]. The `nss-gmac` 12.5 tip date recorded at clone was 22 April 2021; the other four sibling 12.5 tips were from 2024 or 2025 [17]. `nss-clients` had no `NHSS.QSDK.14` tag or branch in the later layout pass; the newest branch by commit date among its 297 heads was `NHSS.QSDK.12.5.5` at `51be82d43ef85079f78aa163d014223b05baa6a2` [16].

**QSDK 13.0.** The `nss-drv` review cloned `NHSS.QSDK.13.0.0.6` at `d5ee67bd84d1ee7ed81eb6758e62a6db5a0cf4c7`, tip subject `[qca-nss-drv] Add support for clearing N2H stats`, commit time 13 November 2024 [18]. The branch inventory lists that same branch and SHA, and also lists other `nss-drv` 13.0 heads, including `NHSS.QSDK.13.0.r1` at `e457397eead9e4a75332ae2fa003fbf273977840` [15]. Those other 13.0 heads were not the checkout used for the 13.0 source review. Sibling trees were not source-reviewed at 13.0 in the files used here.

**QSDK 14.1** was checked as tag `NHSS.QSDK.14.1.r4-00015-O`, not as a branch head. The branch inventory queried heads only, so these tag SHAs come from the directory-layout clones [16]:

| Project | Tag | SHA | Files (C / H) |
| --- | --- | --- | --- |
| `nss-drv` | `NHSS.QSDK.14.1.r4-00015-O` | `673b3e484faefe3324b209f888f1061a6b1776e3` | 480 (235 / 243) |
| `nss-dp` | same tag | `e5e254d467364aca4f5d6648fbf7c863ab5e4f7f` | 124 (59 / 64) |
| `qca-nss-ecm` | same tag | `0f04765cf1775d83c6b0620dc5d553781ddad195` | 172 (81 / 90) |
| `nss-ppe` | same tag | `f3847321ff3afe5597c78b20550e23dbce1fde30` | 344 (136 / 197) |

The 14.1 `nss-drv` checkout lists `nss_hal/ipq95xx`, which the 11.4 default checkout did not list. Both the 12.5 and 13.0 `nss-drv` checkouts also contain `nss_hal/ipq95xx` [16][18]. The 14.1 trees were listed and, where they had `.c` or `.h` files, passed to checkpatch [19]. The source-review notes used for examples in this paper are the 11.4 default-branch `nss-drv` review, the 12.5 and 13.0 `nss-drv` review, the 12.5 sibling review, and the Linux checkout review. Listing a 14.1 directory is not a source review of that tag.

On both 12.5 and 13.0, `nss-drv` has three top-level directories: `exports`, `nss_data_plane`, and `nss_hal`. Each of those two checkouts has 235 `.c` files. That count is the size of the listing [18]. The default-branch `nss-drv` inventory is 435 files, 213 `.c` and 220 `.h` [11][19].

Several default checkouts contained no source, including empty repositories `nss-debug`, `nss-riscv`, `nss-userspace`, `qca-nss-dscpstats`, and `qsdk-lklm-nss-drv`, and default heads of `nss-nsm` and `nss-eip` that resolved to an “Initial empty repository” commit [16][19]. The earlier check pass used branch `nss` for those two trees after recording the empty defaults [11]. The CodeAurora URL for `nss-drv` was not fetched; the recorded failure was a TLS error [16][19]. An OpenWrt feed Makefile pins `nss-drv` at version `d5ee67b` with `QSDK_VERSION` 12.5 [9]. That short hash matches the prefix of the 13.0.0.6 SHA. Both records are kept, and they are not merged into one branch claim.

## 3. How review is done

### 3.1 Public kernel practice

Netdev is the list for `net/` and `drivers/net`, with a `net` tree for fixes and `net-next` for new code. It asks for series of at most 15 patches and, for a driver fix, the hardware that was used [3]. Submitting-patches says each patch should be one logical change and should be checked with checkpatch [1]. The submission checklist also asks for sparse and lock debugging [20]. Lockdep and sparse exist because lock order and semantic errors are hard to see from one reading [21][22]. None of those tools replaced reading the NSS Makefiles in the recorded checks. Google’s public standard says review should improve overall code health, and a change can be approved when it definitely improves that health even if it is not perfect [23]. The Cisco chapter recommends reviews under 200 lines and 30–60 minutes on 100–300 lines [24]. Those are practice standards, not NSS defect-detection rates.

### 3.2 What the source reads did

The `nss-drv` reads were read-only. Each opened file was recorded with what the source does, one observation with a file and line, why the check matters, and what a later human accept/reject loop would store. The notes say they do not assign defect counts, precision, recall, or accuracy, and that the comments are review notes, not confirmed bugs [14][18]. The Linux networking notes use the same limit: they do not report bugs, and they do not claim that every Linux networking module was reviewed [13]. The sibling review opened selected files in five 12.5 trees and states that it did not review every file. File counts excluding `.git` in that note were `nss-clients` 295, `nss-ppe` 236, `qca-nss-ecm` 165, `nss-dp` 78, and `nss-gmac` 16 [17].

A later feedback record, as the Linux notes describe it, would be keyed to the checkout SHA, path, line, and an observation id, with a label such as useful, not-useful, incorrect, or nit, left pending until a person judges it. A kernel `Reviewed-by` tag would stay on the patch discussion and would not replace that per-observation record [13].

### 3.3 Why this code is hard to review from the public record

On the 12.5 branch, the host loads `qca-nss0.bin` or `qca-nss1.bin` with `request_firmware`, maps a firmware load address, and exchanges packets on host-to-NSS and NSS-to-host descriptor rings [9][18]. The driver source refuses skb reuse on kernel versions it does not list, and the comment says the reuse code must be rechecked against Linux skb handling [9][14]. Kernel documentation treats `sk_buff.users`, `skb_clone()`, and shared data refcounts as separate [25]. syzkaller’s external network fuzzer injects packets through TUN/TAP and states that this path does not exercise the driver layer [26]. A clean result from that fuzzer would not cover `nss-drv`. No source used here reports that syzkaller, KASAN, or KCSAN was run on `nss-drv` [9].

The 2015 `nss-gmac` posting was 16 files and 9072 insertions. A reviewer wrote that the driver was too long to review in one piece, asked what an NSS driver was, and asked for standard device-tree bindings. The submitter replied that IPQ806x has two ARM cores and two NSS cores, and that `nss-drv` is the driver for the NSS cores [9]. That exchange is a documentation gap in the public review record.

## 4. Real source examples

The examples below are citations to opened lines. They are review observations. They are not a confirmed-bug list, and they are not scored.

### 4.1 `nss-drv` on the default branch, SHA `60eaf5c50118a04a25a97dc85c51ae04f70ed2cd`

The Makefile builds `qca-nss-drv.o`. PPE objects `nss_ppe.o` and `nss_ppe_vp.o` are added only for `ipq60xx` and `ipq807x` SoC names. The `ipq50xx` block does not add those objects. Line 450 sets `-DNSS_SKB_REUSE_SUPPORT=1` [14]. A review comment about PPE has to name the SoC build.

In `nss_core.c`, skb reuse compiles only for listed kernel ranges and otherwise hits `#error "Check skb recycle code in this file to match Linux version"`. The comment lists “3.4, 3.10, 3.14, 3.18, 4.4 and 5.4” and says the recycle code must be checked against Linux skb handling before a new kernel. `nss_core_skb_can_reuse()` refuses reuse when the skb is shared, cloned, nonlinear, has a destructor, carries conntrack or bridge-netfilter state, or is used with IRQs disabled, among other predicates. The conntrack check is commented as avoiding a deadlock “when ecm is trying to flush a rule” [14].

When an H2N ring lacks space, `nss_core_send_buffer()` sets `TX_STOPPED`, and the comment says those fields will be used for congestion management in future [14]. On this SHA, `nss_hal_firmware_load()` returns the successful `request_firmware` result when the image is smaller than `MIN_IMG_SIZE` (`64*1024`), and that path does not call `release_firmware` [14]. The FSM9010 loader returns 0 without requesting firmware [14]. In `nss_wifi.c`, receive drops `ncm->type >= NSS_WIFI_MAX_MSG` and transmit rejects `ncm->type > NSS_WIFI_MAX_MSG` [14]. Mesh transmit sets `H2N_BIT_FLAG_BUFFER_REUSABLE` [14]. IPQ807x uses 5 N2H rings, 11 H2N rings, and ring size 128, while the core header sizes the host arrays to 15 and 16, and allocation uses `NSS_RING_SIZE + 2` [14].

### 4.2 The same driver on QSDK 12.5 and 13.0

On 12.5, SHA `53a0dc122ec7dc098ba7057147be3916f17de197`, skb reuse is still gated to kernels through 5.4. The comment still lists tested kernels through 5.4. H2N transmit takes the ring lock, consults `nss_index_local`, and rereads the firmware index only if the local free count looks too small. The “in future” congestion comment is still present [18]. Firmware load on 12.5 no longer shows the `MIN_IMG_SIZE` check that the 11.4 review recorded. A search of the 12.5 tree found no `MIN_IMG_SIZE` [18]. Wi-Fi objects are compiled only when `NSS_DRV_WIFIOFFLOAD_ENABLE` is not `n`. PPE objects are still added for `ipq60xx` and `ipq807x`. The IPQ95xx Makefile block adds point-offload and data-plane-lite objects and does not add `nss_ppe.o` [18].

On 13.0, SHA `d5ee67bd84d1ee7ed81eb6758e62a6db5a0cf4c7`, the tested-kernel comment adds 6.6, and the reuse compile gate adds the 6.6.0–6.7.0 range. Reuse refuses an skb when `CONFIG_SKB_EXTENSIONS` is set and `active_extensions` is true; the comment says that check is validated only on kernel 6.6 and needs validation on prior kernels. `nss_core_set_skb_classify()` warns that the API is not supported on 6.6 and asserts. `nss_ppe_init()` still maps with `ioremap_nocache` on both 12.5 and 13.0, while 13.0 firmware load uses the `nss_ioremap` macro [18]. `diff -q` reported the 12.5 and 13.0 Makefiles identical, and reported `nss_wifi.c`, `nss_wifili.c`, and `nss_ppe.c` identical across those two checkouts [18]. The 13.0 tip adds `nss_n2h_stats_write()`, which zeros per-core N2H counters when the user writes 0. The 12.5 tree has no `nss_n2h_stats_write` [18].

These two SHAs do not share one skb-reuse comment. A review note copied from 12.5 onto 13.0 would be wrong about the kernel gate.

### 4.3 Sibling trees on QSDK 12.5

On the 12.5 sibling SHAs, the review recorded observations for a later judgment, not confirmed bugs [17]. In `nss-dp`, timestamp-map failure returns 0 after `register_netdev` has succeeded, `nss_dp_remove` tears down every port, and restore still says `TODO: Re-initialize EDMA dataplane`. In `nss-clients`, VLAN maxima 6 and 8 size different arrays, and mesh if-down uses `||` where the comment says to verify both interfaces. In `qca-nss-ecm`, init returns `-1` rather than a kernel errno. In 12.5 `nss-ppe`, default qdisc priority falls back to 0, and the source comment says that fallback may disrupt traffic. In `nss-gmac`, the timestamp ioctl ignores `copy_from_user`, and bring-up MDIO reads remain, with a comment to remove them after bring-up. The sibling note does not treat a TODO count as a defect count [17].

### 4.4 Linux networking lines a reviewer would check

The Linux notes record checks, not defects [13]. `ip_rcv_core()` drops the skb when the IPv4 header cannot be pulled, then checks length and version before the variable header pull. Bridge and VLAN receive call `skb_share_check()` before rewriting skb metadata. In-tree PPE returns `-EINVAL` when a port index is outside the scheduler table. The notes do not claim that the RMNET mux-id limit is wrong [13].

## 5. Measured checks and their limits

### 5.1 checkpatch counts are style counts

Two checkpatch campaigns were recorded. They used different flags, so their totals are not interchangeable.

The Linux-and-NSS campaign used `perl scripts/checkpatch.pl --no-tree --terse -f` and did not use `--strict`. CHECK counts are 0 because CHECK messages were not requested. On Linux `net/` and `drivers/net/`, 8066 files were checked, 3307 files had a nonzero checkpatch exit, and the run printed 12223 ERROR lines and 42879 WARNING lines. On the NSS-related trees in that campaign, 1683 files were checked and every file had a nonzero exit, with 84901 ERROR lines and 175886 WARNING lines. Most of the NSS-related error total sits in `qca-ssdk`: 82172 ERROR lines, including one file, `src/shell_lib/shell_io.c`, with 9946 ERROR lines [11]. For default-branch `nss-drv`, that campaign checked 433 files and printed 906 ERROR lines and 3988 WARNING lines [11].

The later public-NSS campaign used `checkpatch.pl` version 0.32 with `--no-tree --file --strict --show-types`. `--file` treats each source file as a patch, so the totals include style reports from that mode, including `DOS_LINE_ENDINGS` on files that contain CR characters. The note says these counts are not a functional test result [19]. On that campaign, default-branch `nss-drv` again shows 433 files, 906 errors, and 3988 warnings, and also 9405 checks because `--strict` was on. The 14.1 `nss-drv` tag shows 478 files, 975 errors, 4431 warnings, and 10597 checks. Default `nss-ppe` totals match default `nss-clients`: 248 files, 236 errors, 4932 warnings, and 6047 checks, which is the same default-branch mismatch already described [19].

Kernel documentation already limits what these numbers mean. Checkpatch checks trivial style and is not always right [2]. Submitting-patches calls it a guide [1]. A style count is not a count of functional defects, not a count of review comments, and not an accuracy score. The check notes say so directly: no accuracy percentage is reported [11][19].

### 5.2 The Linux defconfig build succeeded

On the Linux checkout at `19ccdec18fd37b0d8444f1eccf231f2e344450a2`, `make defconfig`, `make prepare`, `make modules_prepare`, `make -j4 net/ drivers/net/`, full `make -j4`, and `make -j4 modules` each exited 0. The full build produced `vmlinux` of 54059200 bytes and `arch/x86/boot/bzImage` of 15054336 bytes, with the log line `Kernel: arch/x86/boot/bzImage is ready (#1)`. `make modules` produced 12 `.ko` files, 10 of them under `net/` and 0 under `drivers/net/`. The built image was not booted. `allmodconfig` was not run. defconfig left options including `CONFIG_BRIDGE`, `CONFIG_DUMMY`, `CONFIG_TUN`, and `CONFIG_VETH` unset, so a zero object count under a directory means that directory produced no object in this defconfig build [11].

### 5.3 NSS modules did not build against that kernel

Each cloned NSS-related tree in the Linux-and-NSS campaign was built with `make -C` the mainline tree `M=` the module tree, after defconfig, prepare, and modules_prepare. No NSS module produced a `.ko`. `nss-drv` exited 2 with `nss_api_if.h:33: fatal error: nss_arch.h: No such file or directory`. `nss-dp` exited 2 on a missing `linux/switch.h`. `nss-clients` with client flags set to `m` exited 2 on a missing `ref/ref_vsi.h`. `qca-nss-ecm` exited 2, including a missing `asm/unaligned.h`. A matching QSDK kernel tree was not cloned [11].

The later NSS check pass found the host kernel `6.12.120+`, with `/lib/modules/6.12.120+/build` absent. Direct `make` in the NSS trees exited 2 with `No targets`, because those Makefiles are kbuild fragments. Module builds against the host modules directory failed because that build directory was missing. Userspace builds failed on clang unused linker flags or a missing `netlink/genl/ctrl.h` [19]. Neither environment built the NSS modules against the vendor kernel those Makefiles expect [11][19].

A successful mainline defconfig build therefore does not show that the NSS drivers compile, and a failed out-of-tree build against mainline does not show that the drivers fail to compile on the kernel they target.

### 5.4 Selftests ran on host kernel 6.12, not on the new bzImage

`tools/testing/selftests/net` first failed to compile because `jsonschema` was missing. After `python3-jsonschema` was installed, the compile exited 0. The executed binaries were run on the host kernel `6.12.120+`, not on the newly built 7.4 `bzImage` [11].

Recorded host-kernel results included `bind_timewait` at `PASSED: 2 / 2`, `udp_splice_checksum` at `pass:54 fail:0`, and `bind_wildcard` at `PASSED: 133 / 133` only after `sudo` and `iproute2`. Unprivileged `bind_wildcard` failed `unshare(CLONE_NEWNET)` with `0 / 133 tests passed` [11].

The full suite of 135 `TEST_PROGS` scripts was not run. No NSS tree contained a runnable selftest suite that the check environment could execute [11][19]. These selftests exercise the running host kernel’s networking. They do not test the unbooted bzImage, and they do not test NSS firmware or NSS descriptor rings.

### 5.5 What the checks did not measure

The recorded work did not boot the new kernel, did not run an `allmodconfig` or an NSS cross build, did not review every listed branch, and did not run a labeled review. File counts, directory listings, and checkpatch totals describe the checkouts. They do not say whether a review comment is correct [11][13][15][19].

## 6. Feedback and evaluation architecture, with published examples

### 6.1 What a review-feedback loop has to store

The source notes already describe the record a later loop would need: checkout SHA, path, line, observation, and a pending human label [13][14]. Published systems show why that record cannot be replaced by a single click.

AutoCommenter defines useful ratio as positive feedback divided by comments that received feedback. Explicit feedback arrived on about 10% of automated review comments. The useful ratio plateaued around 54%. After suppressing 17 non-actionable URLs, it rose from 54% to 66% on developer feedback and from 60% to 74% on rater feedback of about 370 comments. The paper says later suppression and summary edits reached the 80% target. A July 2023 A/B test found no statistically significant change in review duration [27][28].

BitsAI-CR samples daily precision annotation, generally not above 10%, and tracks a weekly Outdated Rate: the share of seen comments whose flagged lines are later modified. The paper says that rate does not prove the comment caused the edit. Over 18 weeks, its narrative says RuleChecker precision rose from 27.9% to 62.6% and ReviewFilter precision peaked at 75%. Go Outdated Rate peaked at 26.7%. Human Outdated Rate is stated as fluctuating between 35% and 46%. The same paper uses other precision baselines in other sections; those sentences are not merged here [28].

Outcome proxies are also published. Greptile reported address rate moving from 19% to 55+% within two weeks of a per-team downvote filter, and said prompting and an LLM severity judge did not produce that result [28]. Roblox reported acceptance rising from 24% at launch to 73%, and 77% for 11 September to 9 December 2026, without isolating the feedback loop from other changes [28]. Cursor reported Bugbot resolution rate of 52% at launch and 78.13% later, and did not attribute that move to learned rules [28]. Google’s comment-resolution assistant found raw thumbs relatively uninformative; applied edits resolved 4.9% of comments in V1 and 7.5% in V2 [28]. At Beko, 73.8% of 1,408 labeled bot comments were “Resolved” and 21.3% were “Won’t Fix,” and average pull-request closure time rose from 5 hours 52 minutes to 8 hours 20 minutes. That study does not report retraining from the labels [28][29]. A later study found automated-judge agreement with those labels of about 0.44 to 0.62 [28].

### 6.2 Benchmarks that score comments, and what they do not score

SWR-Bench uses 1,000 manually verified GitHub pull requests and an LLM judge whose hit agreement with humans is reported as about 90%. The top combination named in the results prose, PR-Review with Gemini-2.5-Pro, has overall precision 16.65%, recall 23.18%, and F1 19.38%. The paper says low precision reflects a high false-positive rate, and that current systems are not yet ready for real-world code review deployment on this benchmark [30]. Ground truth is structured change-actions judged by an LLM evaluator, not developer acceptance in a live NSS review.

RevMate’s live study reported acceptance of 8.1% of generated comments at Mozilla and 7.2% at Ubisoft. “Ignore - Incorrect comment” was 142 comments (33.3%) at Mozilla and 184 (15.1%) at Ubisoft, after an LLM judge had already filtered comments [31]. Tufano and colleagues found that starting from a ChatGPT review did not identify more high-severity injected issues than manual review and did not save time; final reviews in that condition uncovered a median of 50% of injected issues, the same median as manual reviews [32]. Liu, Lin, and Thongtanunam manually labeled generated review comments and reported hallucination rates of 47.0%, 46.2%, and 42.8% for three models [33].

Tufano et al. 2022 measured perfect prediction, meaning the model output was identical to the reviewer comment or the revised code. Code-to-comment perfect prediction at k = 1 was 2.12% with pretraining. The paper’s manual analysis found that many non-identical outputs were still semantically equivalent, so perfect-prediction rate understates usefulness [34]. CodeReviewer’s change-quality task, which classifies whether a diff hunk needs review, reported accuracy 73.89. That task is not comment quality. Comment-generation BLEU was 5.32, which the paper says is still lower than 10 [35]. None of these figures is a measurement of review accuracy on the NSS or Linux checkouts in this paper.

### 6.3 An architecture that matches the evidence

A feedback architecture consistent with the sources has four separate stores.

1. **Source observation.** SHA, path, line, quoted predicate, and the Makefile or kernel gate that decides whether the line is in the build. The 12.5 and 13.0 reuse gates show why the SHA is part of the key.
2. **Human label.** Useful, not useful, incorrect, or nit, with a reason. Pending until a person judges the observation. Style nits stay labeled as nits.
3. **Outcome proxy.** Whether a later commit touched the cited lines, stored as a proxy. BitsAI-CR and AutoCommenter both say a later edit does not prove the comment caused the edit [27][28].
4. **Eval case.** A reconstructed review-time tree, a comment or a required silence, and a label checked by a person before the case enters the suite. The Roblox paper describes engineer validation of labels before a case enters its suite, and says engineers decide which improvements would overfit the benchmark [28]. That paper does not publish the suite’s precision or recall.

Sparse thumbs can steer suppression, as AutoCommenter and Greptile describe, and they cannot be the accuracy label. CR-Bench reports that raising recall can lower signal-to-noise, and that resolution rate alone can hide that tradeoff [28].

## 7. NeoSigma and RELAI limits

NeoSigma and RELAI were identified from public pages on 24 December 2026. No product was run [12].

NeoEval grades whether an agent completed a task, using verifiers that return pass or fail. No public NeoSigma page found in that search describes comment precision, recall, or usefulness. A custom verifier can grade a trace, but the public verifier-import skill says the verifier sees one trace plus its prompt and has no access to source code. No NeoSigma page named Linux or NSS [12].

RELAI’s `code-review` judge scores a code change for test quality, change scope, and codebase fit. It does not score review comments. A custom judge could be written for an agent’s comments. MergeReady-Bench has 50 tasks from 20 repositories, and Linux and NSS are not among them. Its figure that 57% of test-passing fixes were not merge-ready is a result on that benchmark [12]. The older RELAI SDK URLs were not reachable on the check date. `rel.ai` is a different product [12]. Neither tool was run, and neither supplies a Linux or NSS review-accuracy figure.

## 8. What would be needed to measure review accuracy

The check notes state that no review-accuracy experiment was run, so no accuracy percentage is given [11]. The following requirements follow from the gaps in the evidence. They are a measurement design, not a result.

**Pin the tree.** Every comment must name the repository, the ref, and the full SHA. Default-branch `nss-drv` at `60eaf5c50118a04a25a97dc85c51ae04f70ed2cd` is not QSDK 12.5 at `53a0dc122ec7dc098ba7057147be3916f17de197`, and neither is 13.0.0.6 at `d5ee67bd84d1ee7ed81eb6758e62a6db5a0cf4c7` or the 14.1 tag at `673b3e484faefe3324b209f888f1061a6b1776e3`. A comment about the skb-reuse kernel gate has to say which of those SHAs was read. The `nss-ppe` default branch has to be rejected as a PPE checkout, because it matches `nss-clients` [16][17].

**Separate the tasks.** Style, buildability, functional lifetime, and comment usefulness are different labels. checkpatch totals stay in the style column. A successful Linux defconfig build stays in the mainline-build column. A failed NSS build against that kernel stays in the “wrong kernel tree” column until a matching QSDK kernel is used. Selftests on host kernel 6.12 stay labeled as host-kernel results.

**Write the rubric before scoring.** Human studies show that most review comments are not defect reports [4][5][6]. A rubric that counts only confirmed functional bugs will mark many useful maintainability comments as misses, and a rubric that counts any comment as a hit will reward noise. SWR-Bench, RevMate, and AutoCommenter already show that precision, acceptance, and useful ratio move differently [27][30][31]. The rubric should say whether a comment is judged against the cited lines, against a later patch, or against a seeded defect.

**Collect independent human labels.** Microsoft usefulness scores came from a classifier with error around 15%, not from a direct rating of every comment [7]. Beko labels can be applied inconsistently, and a later study found automated judges agreed with those labels at about 0.44 to 0.62 [28][29]. Labels need people who can read the cited lines, and they need to stay attached to the SHA. The source notes leave labels pending for that reason [13].

**Include silence cases and keep metrics separate.** Clean changes, Makefile paths where PPE is not compiled, and kernel versions outside the reuse gate should require silence. Precision, recall, and usefulness can be computed only against the labeled corpus. Checkpatch totals, selftest counts, BLEU, and vendor resolution rates are different measurements [28][30]. NeoSigma or RELAI could host a custom judge only after that corpus exists [12].

Until those steps are done, review accuracy on these trees has not been measured.

## 9. Conclusion

Public NSS and Linux networking code can be reviewed only after the branch, the SoC build, and the kernel version are named. The default CodeLinaro branches are often older migration heads, and one default branch does not even contain the project a reviewer asked for. Source examples show why: skb reuse is compiled against a kernel list that differs between 12.5 and 13.0, PPE objects are Makefile-gated, and sibling drivers contain lifetime, probe, and bounds checks that a style script does not classify as review comments.

The measured checks are useful and narrow. checkpatch produced style counts. The Linux defconfig build succeeded and was not booted. NSS modules did not build against that mainline kernel. Selftests ran on host kernel 6.12, not on the new bzImage. None of those results is a review-accuracy score.

Published feedback systems improve deployed comment tools by filtering, sampling, and watching whether later code changes. They also show that thumbs are sparse and that outcome proxies are incomplete. Measuring review accuracy on these trees still requires a SHA-pinned corpus, a rubric that separates style from defects and from usefulness, independent human labels, and silence cases. That measurement has not been done.

## References

[1] Submitting patches. https://docs.kernel.org/process/submitting-patches.html
[2] checkpatch. https://docs.kernel.org/dev-tools/checkpatch.html
[3] Netdev maintainer guide. https://docs.kernel.org/process/maintainer-netdev.html
[4] Bacchelli and Bird. 2013. ICSE. DOI https://doi.org/10.1109/ICSE.2013.6606617
[5] Czerwonka, Greiler, and Tilford. 2015. ICSE Companion. DOI https://doi.org/10.1109/ICSE.2015.131
[6] Mäntylä and Lassenius. 2009. IEEE TSE 35(3).
[7] Bosu, Greiler, and Bird. 2015. MSR.
[8] Paul, Turzo, and Bosu. 2021. ICSE.
[9] Public NSS and Linux review notes; opened sources include https://git.codelinaro.org/clo/qsdk/oss/lklm/nss-drv
[10] Linux one-level listing at `19ccdec18fd37b0d8444f1eccf231f2e344450a2`
[11] Linux networking and public NSS check results, 24 December 2026
[12] NeoSigma and RELAI identification note. https://neosigma.ai/ and https://relai.ai/
[13] Linux networking review notes at the same commit; modules not all opened
[14] `nss-drv` default-branch review at `60eaf5c50118a04a25a97dc85c51ae04f70ed2cd`
[15] CodeLinaro branch inventory, 27 projects, 3584 heads, no source review
[16] Public NSS directory layout, including tag `NHSS.QSDK.14.1.r4-00015-O`
[17] Sibling review at `NHSS.QSDK.12.5`
[18] `nss-drv` review at 12.5 `53a0dc122ec7dc098ba7057147be3916f17de197` and 13.0.0.6 `d5ee67bd84d1ee7ed81eb6758e62a6db5a0cf4c7`
[19] Public NSS module check results, checkpatch 0.32
[20] https://docs.kernel.org/process/submit-checklist.html
[21] https://docs.kernel.org/process/4.Coding.html
[22] https://docs.kernel.org/dev-tools/sparse.html
[23] https://google.github.io/eng-practices/review/reviewer/standard.html
[24] Cohen, Brown, and Teleki. 2006. Cisco case study in Best Kept Secrets of Peer Code Review.
[25] https://docs.kernel.org/networking/skbuff.html
[26] syzkaller external network fuzzing note
[27] Vijayvergiya et al. 2024. AutoCommenter. arXiv:2405.13565
[28] Feedback and evaluation evidence note, including BitsAI-CR arXiv:2501.15134
[29] Cihan et al. 2025. arXiv:2412.18531
[30] Zeng et al. SWR-Bench. arXiv:2509.01494
[31] Olewicki et al. arXiv:2411.07091
[32] Tufano et al. 2025. arXiv:2411.11401
[33] Liu, Lin, and Thongtanunam. IJCNLP-AACL 2025
[34] Tufano et al. 2022. ICSE
[35] Li et al. 2022. ESEC/FSE. arXiv:2203.09095

## Methods note

Input files, all under the project internal notes: `code-review-evidence.md`, `feedback-eval-evidence.md`, `nss-linux-review.md`, `eval-tools-neo-rel.md`, `nss-drv-module-review.md`, `nss-drv-qsdk-review.md`, `nss-sibling-module-review.md`, `linux-net-module-review.md`, `linux-net-one-level-listing.md`, `nss-directory-layout.md`, `nss-module-test-results.md`, `nss-branch-inventory.md`, and `linux-nss-test-results.md`. No figure in this paper was computed for the paper. Ranges were not substituted for separately reported percentages. The unused Bacchelli and Bird “44%” motivation figure, which the code-review evidence note says was not found in the opened PDF, is not used.
