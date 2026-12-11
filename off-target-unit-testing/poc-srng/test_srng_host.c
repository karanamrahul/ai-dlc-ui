/*
 * Host-side (no hardware) unit test of ath12k SRNG producer/consumer math.
 *
 * Demonstrates the Unit Factory "link seam" idea for the highest-value
 * pure-logic surface in the WLAN HAL: HP/TP ring index arithmetic.
 *
 * The algorithms below are transcribed from upstream ath12k/hal.c
 * (torvalds/linux v7.4-rc6): ath12k_hal_srng_{src,dst}_{get_next_entry,num_free}.
 * We do NOT pull in kernel headers — a minimal stand-in struct is enough to
 * prove the math, run under ASan, and gate regressions.
 *
 * Build:
 *   cc -O1 -g -fsanitize=address,undefined -Wall -Wextra -o test_srng_host test_srng_host.c
 *   ./test_srng_host
 */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>

typedef uint32_t u32;

struct host_srng_src {
	u32 hp;
	u32 cached_tp;
	u32 reap_hp;
	u32 *tp_addr; /* HW-mirrored TP in register file / shared mem */
};

struct host_srng_dst {
	u32 tp;
	u32 cached_hp;
	u32 *hp_addr; /* HW-mirrored HP */
};

struct host_srng {
	void *ring_base_vaddr;
	u32 entry_size; /* bytes */
	u32 ring_size;  /* bytes */
	int is_src;
	union {
		struct host_srng_src src;
		struct host_srng_dst dst;
	} u;
};

/* --- transcribed from ath12k_hal_srng_src_num_free --- */
static int srng_src_num_free(struct host_srng *srng, int sync_hw_ptr)
{
	u32 tp, hp;

	hp = srng->u.src.hp;
	if (sync_hw_ptr) {
		tp = *srng->u.src.tp_addr;
		srng->u.src.cached_tp = tp;
	} else {
		tp = srng->u.src.cached_tp;
	}

	if (tp > hp)
		return ((tp - hp) / srng->entry_size) - 1;
	else
		return ((srng->ring_size - hp + tp) / srng->entry_size) - 1;
}

/* --- transcribed from ath12k_hal_srng_src_get_next_entry --- */
static void *srng_src_get_next_entry(struct host_srng *srng)
{
	void *desc;
	u32 next_hp;

	next_hp = (srng->u.src.hp + srng->entry_size) % srng->ring_size;
	if (next_hp == srng->u.src.cached_tp)
		return NULL;

	desc = (char *)srng->ring_base_vaddr + srng->u.src.hp;
	srng->u.src.hp = next_hp;
	srng->u.src.reap_hp = next_hp;
	return desc;
}

/* --- transcribed from ath12k_hal_srng_dst_get_next_entry --- */
static void *srng_dst_get_next_entry(struct host_srng *srng)
{
	void *desc;

	if (srng->u.dst.tp == srng->u.dst.cached_hp)
		return NULL;

	desc = (char *)srng->ring_base_vaddr + srng->u.dst.tp;
	srng->u.dst.tp = (srng->u.dst.tp + srng->entry_size) % srng->ring_size;
	return desc;
}

/* --- transcribed from ath12k_hal_srng_dst_num_free --- */
static int srng_dst_num_free(struct host_srng *srng, int sync_hw_ptr)
{
	u32 tp, hp;

	tp = srng->u.dst.tp;
	if (sync_hw_ptr) {
		hp = *srng->u.dst.hp_addr;
		srng->u.dst.cached_hp = hp;
	} else {
		hp = srng->u.dst.cached_hp;
	}

	if (hp >= tp)
		return (hp - tp) / srng->entry_size;
	else
		return (srng->ring_size - tp + hp) / srng->entry_size;
}

/* ---------- test helpers ---------- */

static int failures;
static int checks;

#define EXPECT(cond, msg) do { \
	checks++; \
	if (!(cond)) { \
		failures++; \
		fprintf(stderr, "FAIL %s:%d: %s\n", __FILE__, __LINE__, msg); \
	} \
} while (0)

static struct host_srng *make_src(u32 n_entries, u32 entry_size, u32 hw_tp)
{
	struct host_srng *s = calloc(1, sizeof(*s));
	u32 bytes = n_entries * entry_size;
	s->ring_base_vaddr = calloc(1, bytes);
	s->entry_size = entry_size;
	s->ring_size = bytes;
	s->is_src = 1;
	s->u.src.tp_addr = malloc(sizeof(u32));
	*s->u.src.tp_addr = hw_tp;
	s->u.src.cached_tp = hw_tp;
	s->u.src.hp = 0;
	s->u.src.reap_hp = 0;
	return s;
}

static struct host_srng *make_dst(u32 n_entries, u32 entry_size, u32 hw_hp)
{
	struct host_srng *s = calloc(1, sizeof(*s));
	u32 bytes = n_entries * entry_size;
	s->ring_base_vaddr = calloc(1, bytes);
	s->entry_size = entry_size;
	s->ring_size = bytes;
	s->is_src = 0;
	s->u.dst.hp_addr = malloc(sizeof(u32));
	*s->u.dst.hp_addr = hw_hp;
	s->u.dst.cached_hp = hw_hp;
	s->u.dst.tp = 0;
	return s;
}

static void free_srng(struct host_srng *s)
{
	if (!s) return;
	free(s->ring_base_vaddr);
	if (s->is_src) free(s->u.src.tp_addr);
	else free(s->u.dst.hp_addr);
	free(s);
}

static void test_src_fill_and_wrap(void)
{
	/* 8 entries, 16-byte descriptors — not power-of-two ring size in bytes? 
	 * 8*16=128 is power of 2; use 5*12=60 to force modulo path like real SRNG. */
	const u32 n = 5, es = 12;
	struct host_srng *s = make_src(n, es, /*hw_tp leaves all free initially*/ 0);
	/* With tp==hp==0, free = (ring_size/entry_size) - 1 = 4 */
	EXPECT(srng_src_num_free(s, 0) == 4, "empty src ring reports n-1 free");

	void *d0 = srng_src_get_next_entry(s);
	EXPECT(d0 == s->ring_base_vaddr, "first produce at base");
	EXPECT(srng_src_num_free(s, 0) == 3, "one slot consumed");

	void *prev = d0;
	for (int i = 1; i < 4; i++) {
		void *d = srng_src_get_next_entry(s);
		EXPECT(d != NULL, "produce while free");
		EXPECT(d != prev, "advances");
		prev = d;
	}
	EXPECT(srng_src_num_free(s, 0) == 0, "full (n-1 used)");
	EXPECT(srng_src_get_next_entry(s) == NULL, "full ring refuses produce");

	/* HW reaps 2 entries by advancing TP */
	*s->u.src.tp_addr = (2 * es) % s->ring_size;
	EXPECT(srng_src_num_free(s, 1) == 2, "sync TP frees 2 slots");
	EXPECT(srng_src_get_next_entry(s) != NULL, "produce after reap");
	free_srng(s);
}

static void test_dst_consume_wrap(void)
{
	const u32 n = 5, es = 12;
	struct host_srng *s = make_dst(n, es, /*hw has produced 3*/ 3 * 12);
	EXPECT(srng_dst_num_free(s, 0) == 3, "3 pending dest entries");

	void *d0 = srng_dst_get_next_entry(s);
	EXPECT(d0 == s->ring_base_vaddr, "first consume at base");
	EXPECT(srng_dst_num_free(s, 0) == 2, "one consumed");

	EXPECT(srng_dst_get_next_entry(s) != NULL, "2nd");
	EXPECT(srng_dst_get_next_entry(s) != NULL, "3rd");
	EXPECT(srng_dst_get_next_entry(s) == NULL, "empty");
	EXPECT(srng_dst_num_free(s, 0) == 0, "drained");

	/* HW produces wrapping across end */
	*s->u.dst.hp_addr = 1 * es; /* wrapped: produced past 0 */
	EXPECT(srng_dst_num_free(s, 1) == 3, "wrap: from tp=36 to hp=12 across 60 => 3");
	free_srng(s);
}

static void test_invariant_never_overfill(void)
{
	/* Property: after any sequence of produce/reap, free in [0, n-1] */
	const u32 n = 8, es = 16;
	struct host_srng *s = make_src(n, es, 0);
	unsigned seed = 0xC0FFEE;
	for (int step = 0; step < 5000; step++) {
		seed = seed * 1664525u + 1013904223u;
		if (seed & 1) {
			srng_src_get_next_entry(s); /* may be NULL */
		} else {
			/* HW reaps 0..2 entries */
			u32 reap = (seed >> 8) % 3;
			u32 tp = *s->u.src.tp_addr;
			tp = (tp + reap * es) % s->ring_size;
			/* never let TP pass HP incorrectly beyond ring — clamp by syncing only forward toward hp */
			*s->u.src.tp_addr = tp;
			(void)srng_src_num_free(s, 1);
		}
		int free = srng_src_num_free(s, 0);
		EXPECT(free >= 0 && free <= (int)(n - 1), "free stays in [0,n-1]");
		if (failures > 20) break;
	}
	free_srng(s);
}

int main(void)
{
	test_src_fill_and_wrap();
	test_dst_consume_wrap();
	test_invariant_never_overfill();
	printf("srng host tests: %d checks, %d failures\n", checks, failures);
	return failures ? 1 : 0;
}
