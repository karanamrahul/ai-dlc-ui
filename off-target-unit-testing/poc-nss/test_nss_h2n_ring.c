/*
 * Host-side unit test for NSS-style H2N / N2H descriptor rings.
 *
 * WHAT THIS IS
 *   Public qca-nss-drv (nss_core.h) exposes Host→NSS (H2N) and NSS→Host (N2H)
 *   descriptor rings with an HLOS producer/consumer index. Proprietary NSS FW
 *   blobs are NOT here. We dual-target the *ring + message contract* that the
 *   host driver must get right — the Unit Factory seam for the NSS host layer.
 *
 * WHAT WE TEST
 *   1) H2N enqueue advances hlos_index and refuses when full
 *   2) NSS-side consume frees slots (simulated FW drain)
 *   3) N2H host dequeue of FW-produced descriptors
 *   4) Invariant: never overwrite an unread descriptor (queue full)
 *   5) Fault inject: "TX stopped" flag blocks enqueue (mirrors
 *      NSS_H2N_DESC_RING_FLAGS_TX_STOPPED in public nss_core.h)
 *
 * Reference shape (public): NSS_H2N_DESC_RING_NUM=16, NSS_N2H_DESC_RING_NUM=15
 *   struct hlos_h2n_desc_rings { desc_ring; hlos_index; lock; flags; ... }
 *
 * Build:  make test
 */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>

#define NSS_H2N_DESC_RING_NUM 16
#define NSS_N2H_DESC_RING_NUM 15
#define NSS_H2N_DESC_RING_FLAGS_TX_STOPPED 0x1u

/* Minimal descriptor — opaque payload the real driver would DMA to NSS */
struct nss_desc {
	uint32_t opaque;   /* buffer / msg cookie */
	uint16_t len;
	uint16_t type;     /* e.g. packet vs control msg */
};

struct h2n_ring {
	struct nss_desc *descs;
	uint32_t size;       /* number of descriptors (power of two friendly) */
	uint32_t hlos_index; /* host produce index (public field name) */
	uint32_t nss_index;  /* simulated NSS consume index */
	uint32_t flags;
	uint64_t tx_q_full_cnt;
};

struct n2h_ring {
	struct nss_desc *descs;
	uint32_t size;
	uint32_t hlos_index; /* host consume index */
	uint32_t nss_index;  /* simulated NSS produce index */
};

static int failures, checks;
#define EXPECT(c, msg) do { \
	checks++; \
	if (!(c)) { failures++; fprintf(stderr, "FAIL %s:%d: %s\n", __FILE__, __LINE__, msg); } \
} while (0)

static uint32_t next_idx(uint32_t i, uint32_t size)
{
	return (i + 1) % size;
}

static uint32_t h2n_free(const struct h2n_ring *r)
{
	/* leave one slot empty so full != empty */
	if (r->nss_index > r->hlos_index)
		return r->nss_index - r->hlos_index - 1;
	return r->size - r->hlos_index + r->nss_index - 1;
}

static int h2n_enqueue(struct h2n_ring *r, struct nss_desc d)
{
	if (r->flags & NSS_H2N_DESC_RING_FLAGS_TX_STOPPED) {
		r->tx_q_full_cnt++;
		return -1;
	}
	if (h2n_free(r) == 0) {
		r->tx_q_full_cnt++;
		return -1;
	}
	r->descs[r->hlos_index] = d;
	r->hlos_index = next_idx(r->hlos_index, r->size);
	return 0;
}

/* Simulated NSS FW draining the H2N ring */
static int h2n_nss_consume(struct h2n_ring *r, struct nss_desc *out)
{
	if (r->nss_index == r->hlos_index)
		return -1; /* empty */
	*out = r->descs[r->nss_index];
	r->nss_index = next_idx(r->nss_index, r->size);
	return 0;
}

static uint32_t n2h_pending(const struct n2h_ring *r)
{
	if (r->nss_index >= r->hlos_index)
		return r->nss_index - r->hlos_index;
	return r->size - r->hlos_index + r->nss_index;
}

static int n2h_nss_produce(struct n2h_ring *r, struct nss_desc d)
{
	uint32_t nxt = next_idx(r->nss_index, r->size);
	if (nxt == r->hlos_index)
		return -1; /* would overwrite unread */
	r->descs[r->nss_index] = d;
	r->nss_index = nxt;
	return 0;
}

static int n2h_host_dequeue(struct n2h_ring *r, struct nss_desc *out)
{
	if (r->hlos_index == r->nss_index)
		return -1;
	*out = r->descs[r->hlos_index];
	r->hlos_index = next_idx(r->hlos_index, r->size);
	return 0;
}

static struct h2n_ring *make_h2n(uint32_t size)
{
	struct h2n_ring *r = calloc(1, sizeof(*r));
	r->descs = calloc(size, sizeof(struct nss_desc));
	r->size = size;
	return r;
}

static struct n2h_ring *make_n2h(uint32_t size)
{
	struct n2h_ring *r = calloc(1, sizeof(*r));
	r->descs = calloc(size, sizeof(struct nss_desc));
	r->size = size;
	return r;
}

static void test_h2n_fill_and_drain(void)
{
	struct h2n_ring *r = make_h2n(8);
	EXPECT(h2n_free(r) == 7, "empty H2N has size-1 free");

	for (uint32_t i = 0; i < 7; i++) {
		struct nss_desc d = { .opaque = i, .len = 64, .type = 1 };
		EXPECT(h2n_enqueue(r, d) == 0, "enqueue while free");
	}
	EXPECT(h2n_free(r) == 0, "full");
	EXPECT(h2n_enqueue(r, (struct nss_desc){0}) == -1, "full refuses");
	EXPECT(r->tx_q_full_cnt == 1, "tx_q_full_cnt bumped");

	struct nss_desc out;
	EXPECT(h2n_nss_consume(r, &out) == 0 && out.opaque == 0, "NSS drains first");
	EXPECT(h2n_enqueue(r, (struct nss_desc){ .opaque = 99 }) == 0, "slot freed");
	free(r->descs); free(r);
}

static void test_n2h_host_rx(void)
{
	struct n2h_ring *r = make_n2h(8);
	EXPECT(n2h_pending(r) == 0, "empty N2H");

	for (uint32_t i = 0; i < 3; i++)
		EXPECT(n2h_nss_produce(r, (struct nss_desc){ .opaque = 100 + i, .type = 2 }) == 0,
		       "NSS produces");
	EXPECT(n2h_pending(r) == 3, "3 pending");

	struct nss_desc out;
	EXPECT(n2h_host_dequeue(r, &out) == 0 && out.opaque == 100, "host gets first");
	EXPECT(n2h_pending(r) == 2, "2 left");
	free(r->descs); free(r);
}

static void test_tx_stopped_flag(void)
{
	struct h2n_ring *r = make_h2n(4);
	r->flags |= NSS_H2N_DESC_RING_FLAGS_TX_STOPPED;
	EXPECT(h2n_enqueue(r, (struct nss_desc){ .opaque = 1 }) == -1, "TX_STOPPED blocks");
	EXPECT(r->tx_q_full_cnt == 1, "counted");
	r->flags &= ~NSS_H2N_DESC_RING_FLAGS_TX_STOPPED;
	EXPECT(h2n_enqueue(r, (struct nss_desc){ .opaque = 1 }) == 0, "cleared allows");
	free(r->descs); free(r);
}

/* Property: random H2N enqueue/consume never corrupts indices */
static void test_h2n_invariant(void)
{
	struct h2n_ring *r = make_h2n(16);
	unsigned seed = 0x4E550001;
	for (int step = 0; step < 8000; step++) {
		seed = seed * 1664525u + 1013904223u;
		if (seed & 1) {
			struct nss_desc d = { .opaque = seed, .len = 128, .type = 1 };
			(void)h2n_enqueue(r, d);
		} else {
			struct nss_desc out;
			(void)h2n_nss_consume(r, &out);
		}
		uint32_t free_slots = h2n_free(r);
		EXPECT(free_slots < r->size, "free < size");
		EXPECT(r->hlos_index < r->size && r->nss_index < r->size, "indices in range");
		if (failures > 20) break;
	}
	free(r->descs); free(r);
}

int main(void)
{
	test_h2n_fill_and_drain();
	test_n2h_host_rx();
	test_tx_stopped_flag();
	test_h2n_invariant();
	printf("nss H2N/N2H host tests: %d checks, %d failures\n", checks, failures);
	printf("note: ring contract model from public qca-nss-drv nss_core.h; not proprietary FW\n");
	return failures ? 1 : 0;
}
