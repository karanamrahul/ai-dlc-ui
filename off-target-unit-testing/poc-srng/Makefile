CFLAGS ?= -O1 -g -Wall -Wextra
SANITIZE ?= -fsanitize=address,undefined

.PHONY: all test coverage clean

all: test_srng_host

test_srng_host: test_srng_host.c
	gcc $(CFLAGS) $(SANITIZE) -o $@ $<

test: test_srng_host
	./test_srng_host

coverage: test_srng_host.c
	gcc -O0 -g -fprofile-arcs -ftest-coverage -Wall -o test_srng_cov $<
	./test_srng_cov
	gcov -b test_srng_host.c

clean:
	rm -f test_srng_host test_srng_cov *.gcda *.gcno *.gcov
