# Prompt: high-level NSS architecture diagram

Use this prompt to generate a high-level architecture diagram of the public NSS (Networking Subsystem) host software. The result must be an architecture diagram, not only a call flow or a numbered packet story.

Organization name in the published page: **Bombadil Broadband**. Keep NSS and other technical identifiers (`nss-drv`, `nss-hal`, `nss-dp`, `nss-clients`, `qca-nss-ecm`, `nss-ppe`, `qca-nss0.bin`, `qca-nss1.bin`, H2N, N2H). Do not use the real company name.

Do not invent hardware blocks, firmware internals, or a SoC floorplan. Draw only modules and relationships that the recorded notes name, and mark every relationship the notes do not establish as unknown.

## Sources (facts only)

Read these recorded public-tree notes. Do not add blocks or wires from memory or marketing material.

- `/cursor/stores/bc-01a2a77d-ba6c-71dc-add8-e53ec3f35072/internal/nss-linux-review.md`
- `/cursor/stores/bc-01a2a77d-ba6c-71dc-add8-e53ec3f35072/internal/nss-drv-qsdk-review.md`
- `/cursor/stores/bc-01a2a77d-ba6c-71dc-add8-e53ec3f35072/internal/nss-sibling-module-review.md`
- `/cursor/stores/bc-01a2a77d-ba6c-71dc-add8-e53ec3f35072/internal/nss-directory-layout.md`

The notes describe public CodeLinaro trees, mostly branch `NHSS.QSDK.12.5` where a SHA was opened. Directory listings also cover default branches and some QSDK 14.1 tags. Keep the diagram at the module level those notes support.

## What to draw

Produce a research-paper architecture figure, not a plain text sketch and not only a call flow. The figure needs labeled boxes, ring symbols for the H2N and N2H queues, a stack symbol for the Linux host path, arrows for packet and control flow, a legend, and a figure caption. Save the figure as SVG or PNG and also as a self-contained HTML page that works at phone width (390px) and desktop width. Use these symbols:

| Symbol | Draw as | Meaning |
| --- | --- | --- |
| H2N descriptor queues | rings | Host-to-NSS descriptor rings (`h2n_desc_rings`) |
| N2H descriptor queues | rings | NSS-to-host descriptor rings (`n2h_desc_ring`) |
| Host call / control path | a stack | Layered host control, not a single function call |
| `nss-drv` | box | Core host driver (`qca-nss-drv`) |
| `nss-hal` | box | HAL that loads firmware and reads device-tree feature flags |
| Firmware `qca-nss0.bin` / `qca-nss1.bin` | boxes | Firmware images the HAL requests. No internal firmware blocks. |
| `nss-dp` | box | NSS dataplane Ethernet driver |
| `nss-clients` | box | Host managers that use the NSS driver |
| `qca-nss-ecm` | box | Connection manager with NSS / PPE / SFE front ends |
| `nss-ppe` | box | Sibling PPE tree. Label the default-branch checkout mismatch. |
| Wi-Fi offload | box | Wi-Fi objects inside `nss-drv`, gated by Makefile and device tree |
| Exception back to Linux | box | Packet return to ordinary Linux networking |

Also draw Linux networking as the top of the host stack, because the notes place ordinary `net/` processing and exception delivery on the host. Do not draw extra SoC engines, DMA units, or firmware threads.

Show architecture, not a call-flow animation: modules, rings, the control stack, recorded wires, and unknown wires. A short recorded-versus-unknown table belongs under the diagram.

Use solid connectors for relationships the notes record. Use dashed connectors, labeled unknown, for relationships the assignment asks to show but the notes do not establish.

## Recorded connections

Draw these as recorded:

1. **`nss-drv` contains `nss-hal`.** `nss-drv` top-level directories are `exports`, `nss_data_plane`, and `nss_hal`. The Makefile builds `qca-nss-drv.o` from core, HAL, data-plane, and gated Wi-Fi and PPE objects.
2. **`nss-hal` loads the two firmware images.** `nss_hal.c` defines `NSS_AP0_IMAGE` as `qca-nss0.bin` and `NSS_AP1_IMAGE` as `qca-nss1.bin` and loads them with `request_firmware`. Platform data includes `load_addr`, “Load address of NSS firmware.”
3. **`nss-drv` owns the H2N and N2H rings.** `nss_core.h` defines host-to-NSS descriptor rings (`h2n_desc_rings`) and NSS-to-host descriptor rings (`n2h_desc_ring`) for each NSS core. Core-header maxima are `NSS_H2N_DESC_RING_NUM` 16 and `NSS_N2H_DESC_RING_NUM` 15. IPQ807x and IPQ95xx headers record `NSS_N2H_RING_COUNT` 5, `NSS_H2N_RING_COUNT` 11, and `NSS_RING_SIZE` 128. Rings are allocated as `sizeof(descriptor) * RING_COUNT * (NSS_RING_SIZE + 2)`.
4. **Host and firmware exchange work on those rings.** The notes say the host maps a firmware load address and exchanges packets and messages on H2N and N2H descriptor rings. H2N transmit takes `spin_lock_bh` on the H2N ring lock. Each interrupt context carries a `napi_struct`. None of the opened `nss-drv` files is a firmware specification, so the firmware-side ring consumer stays a black box.
5. **N2H is a host control node for empty-buffer pools that feed the rings.** `nss_n2h.c` is “NSS N2H node APIs.” Treat N2H node control as part of the host control stack, beside the N2H rings.
6. **Host call / control stack, recorded layers only.** From the notes: Linux networking (`net/`, `drivers/net`); sibling host modules `nss-clients`, `qca-nss-ecm`, and `nss-ppe`; `nss-drv` core and exported protocol headers; `nss-hal` firmware load and feature registration. `nss-clients` Makefile title is “Makefile for the clients using the NSS driver.” `nss-drv` exports headers including `nss_wifi.h`, `nss_wifili_if.h`, `nss_ppe.h`, `nss_ipv4.h`, `nss_ipv6.h`, `nss_ipsec.h`, `nss_pppoe.h`, and `nss_vlan.h`.
7. **`nss-dp` attaches to `nss-drv` data plane.** `nss_data_plane.c` is described as nss-dp callbacks. Open calls `nss_phys_if_open()` with TX/RX descriptor ring addresses. OpenWrt packaging of `qca-nss-drv` depends on `kmod-qca-nss-dp` and `nss-firmware`. The 2015 `nss-gmac` list reply said `nss-drv` can take over the data plane; that is a historical claim about IPQ806x GMAC, not a current `nss-dp` source citation.
8. **`nss-dp` can compile against PPE/SSDK headers.** When `NSS_DP_PPE_SUPPORT` is defined, `nss_dp_main.c` includes SSDK headers `fal/fal_vsi.h` and `ref/ref_vsi.h`. `nss-dp` also has switchdev sources. Draw a recorded compile-time link from `nss-dp` toward PPE/SSDK. Do not draw a live packet path through mainline `qcom-ppe`; the notes say mainline PPE does not document the `nss-drv` firmware interface.
9. **Wi-Fi offload is gated inside `nss-drv`.** Makefile objects for Wi-Fi, vdev, wifili, and MAC database are added when `NSS_DRV_WIFIOFFLOAD_ENABLE` is not `n`. HAL reads device-tree boolean `qcom,wlan-dataplane-offload-enabled`. When the Makefile flag and that feature are enabled, HAL registers a Wi-Fi MAC database. `nss_wifi.c` handles NSS-to-host Wi-Fi messages. `nss_wifili.c` holds radio interface numbers and a thread-scheme lock. Mesh transmit calls `nss_core_send_packet`. `nss-clients` contains `wifi_meshmgr`.
10. **PPE appears in two places.** Inside `nss-drv`, `nss_ppe.c` is the PPE host node (“Verify PPE interface number”), compiled for `ipq60xx` / `ipq807x`, and `nss_ppe_init()` runs under `NSS_DRV_PPE_ENABLE`. Separately, sibling tree `nss-ppe` on `NHSS.QSDK.12.5` lists `clients`, `drv`, `exports`, `netlink`, `test`, and `Makefile`. `qca-nss-ecm` has `frontends/ppe`. Draw the sibling `nss-ppe` box and the in-driver `nss_ppe` node as related by name and by ECM’s PPE front end. Do not invent a call from `nss-ppe` into firmware.
11. **`qca-nss-ecm` sits on the host slow path until acceleration.** `ecm_classifier.h` documents “Default slow path packets allowed before the acceleration.” Front ends include `frontends/nss`, `frontends/ppe`, and `frontends/sfe`. skb-reuse comments in `nss_core.c` mention avoiding a deadlock “when ecm is trying to flush a rule.” Draw ECM on the host stack with recorded front-end names. The exact ECM-to-`nss-drv` rule-install API was not opened in these notes.
12. **Exception / host return is named, and the mechanism is thin.** `nss-clients` default commit `b24e15db` is titled “[qca-nss-clients] Support for exception packets to host.” The advertised default branch of `nss-ppe` currently resolves to that same commit. ECM slow-path delay is recorded. Draw the exception box back to Linux, and label the wire with those recorded titles and the slow-path sentence. Do not invent N2H exception opcodes or a firmware exception engine.

## Unknown connections

Mark these as unknown. Keep the boxes if the assignment requires them; do not invent a solid wire.

1. **Firmware internals.** The notes record file names, `request_firmware`, and `load_addr`. They do not record firmware threads, memory maps beyond the load address and ring shared memory, or how firmware consumes a descriptor.
2. **Which firmware image owns which ring set** beyond “each NSS core” and the two image names.
3. **Exact exception path.** The notes do not open a function that classifies a packet as an exception, nor a sequence from firmware or PPE to a Linux `netif_receive_skb` equivalent. The default-commit title and the ECM slow-path sentence are the only recorded exception/slow-path facts.
4. **Direct runtime call from sibling `nss-ppe` into `nss-drv`.** The sibling review opened `nss-ppe` layout and some PPE driver files. It did not establish the exported `nss-drv` entry points those files call.
5. **Direct runtime call from `qca-nss-ecm` `frontends/nss` into a named `nss-drv` API.** Front-end directory names and the skb-reuse deadlock comment are recorded. The front-end source was not line-reviewed in the sibling note.
6. **Wi-Fi radio hardware to firmware.** The notes record host Wi-Fi objects, device-tree gating, and message handlers. They do not specify the radio-to-firmware packet path.
7. **`nss-clients` manager to firmware.** Clients are recorded as using the NSS driver. Per-manager transmit functions were not all opened. VLAN, bridge, and mesh-manager observations exist; a full manager-to-ring map does not.
8. **IPQ95xx point-offload data path as a second architecture.** Makefile notes say IPQ95xx uses `nss_data_plane_lite` and omits `nss_ppe.o`. Do not draw a second SoC diagram. A caption may say those gates exist.
9. **Mainline PPE / EDMA host delivery as the NSS exception path.** Mainline PPE documentation describes host delivery through EDMA. The notes say that stack does not document the `nss-drv` firmware interface.
10. **Default-branch `nss-ppe` contents.** That checkout matched `nss-clients`, not the PPE tree. Unknown whether a reviewer of the advertised default branch is looking at PPE code.

## Output requirements

- Research-paper architecture figure: labeled boxes, ring symbols, stack symbol, arrows, legend, and figure caption. A plain text sketch is not acceptable.
- High-level architecture diagram, not only a call flow.
- Symbols listed above, visually distinct: rings, stack, and boxes.
- Draw only recorded connections as arrows. List unknown relationships in the caption or notes; do not invent wires for them.
- Include Wi-Fi offload, `nss-dp`, `nss-ppe`, ECM, clients, firmware, and exception back to Linux.
- Legend that separates recorded connections from unknown connections.
- Phone width and desktop width must both work: no horizontal page overflow at 390px; labels wrap; tables scroll or stack.
- Self-contained HTML. No network calls.
- Organization: Bombadil Broadband. Keep NSS and technical identifiers.
- Footer: facts come only from the four notes; the page is not a hardware specification.

Write the generation prompt to `/cursor/stores/bc-01a2a77d-ba6c-71dc-add8-e53ec3f35072/docs/nss-architecture-prompt.md`, the figure to `/cursor/stores/bc-01a2a77d-ba6c-71dc-add8-e53ec3f35072/docs/nss-architecture.svg` (PNG optional), and the page to `/cursor/stores/bc-01a2a77d-ba6c-71dc-add8-e53ec3f35072/docs/nss-architecture.html`.
