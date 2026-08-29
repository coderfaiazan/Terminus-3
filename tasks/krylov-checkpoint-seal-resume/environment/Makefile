CC = gcc
CFLAGS = -O2 -std=c11 -Wall -Wextra -Ilib
SRC = \
	lib/common.c \
	stage_p/coord/phase_roll.c \
	stage_p/coord/legacy_roll.c \
	stage_p/coord/tick_live.c \
	stage_r/link/order_pass.c \
	stage_r/link/probe_order.c \
	stage_c/filter/pair_tie.c \
	stage_c/filter/archive_scan.c \
	stage_c/filter/pull_snap.c \
	stage_r/harness/run_sequence.c \
	cmd/exec/main.c

.PHONY: all clean

all: bin/exec

bin/exec: $(SRC) lib/common.h
	mkdir -p bin
	$(CC) $(CFLAGS) -o $@ $(SRC) -lm
	chmod a+rwx bin $@

clean:
	rm -f bin/exec
