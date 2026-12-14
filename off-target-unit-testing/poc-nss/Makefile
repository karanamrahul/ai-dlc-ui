CFLAGS ?= -O1 -g -Wall -Wextra
SANITIZE ?= -fsanitize=address,undefined

.PHONY: all test clean

all: test_nss_h2n_ring

test_nss_h2n_ring: test_nss_h2n_ring.c
	gcc $(CFLAGS) $(SANITIZE) -o $@ $<

test: test_nss_h2n_ring
	./test_nss_h2n_ring

clean:
	rm -f test_nss_h2n_ring
