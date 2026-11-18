"""Fixed byte producer for collector lifecycle tests; never a command runner."""
import os
import signal
import sys
import time

SCENARIOS = ('normal', 'fragmented', 'invalid', 'empty', 'nonzero', 'silent',
             'ignore-term', 'descendant', 'closed-pipes', 'flood', 'stderr-flood', 'long-line')
LINES = (b'RAM 1200/8000MB CPU [5%@1000,off] GR3D_FREQ 10%@300 cpu@40C VDD_IN 1000mW/900mW\n',
         b'RAM 1201/8000MB CPU [6%@1000,off] GR3D_FREQ 12%@[300,600] cpu@41C VDD_IN 2000mW/1000mW\n',
         b'RAM 1202/8000MB CPU [7%@1000,off] GR3D_FREQ 15%@400 cpu@42C VDD_IN 3000mW/2000mW\n')


def main():
    if len(sys.argv) != 3 or sys.argv[1] != '--scenario' or sys.argv[2] not in SCENARIOS:
        raise SystemExit(2)
    case = sys.argv[2]
    if case == 'empty':
        return
    if case == 'silent':
        time.sleep(60)
        return
    if case in ('ignore-term', 'descendant'):
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
    if case == 'descendant':
        child = os.fork()
        if child == 0:
            os.write(2, ('descendant_pid=' + str(os.getpid()) + '\n').encode())
            time.sleep(60)
            os._exit(0)
        # Exit the session leader while its child retains both output pipes.
        os.write(1, LINES[0])
        return
    if case == 'closed-pipes':
        os.close(1)
        os.close(2)
        time.sleep(60)
        return
    if case == 'flood':
        while True:
            os.write(1, LINES[0] * 100)
    if case == 'stderr-flood':
        os.write(1, LINES[0])
        for _ in range(32):
            os.write(2, b'e' * 4096)
        os.write(1, LINES[-1])
        return
    if case == 'long-line':
        os.write(1, LINES[0] + b'x' * 100_000)
        return
    if case == 'invalid':
        os.write(1, LINES[0] + b'\xff\xfe\n' + b'cpu@..C\n' + b'new unknown field\n' + LINES[-1] + b'cpu@99C')
        return
    if case == 'nonzero':
        os.write(1, LINES[0])
        os.write(2, b'fixed fixture failure\n')
        raise SystemExit(7)
    for line in LINES:
        if case == 'fragmented':
            for part in (line[:5], line[5:31], line[31:]):
                os.write(1, part)
                time.sleep(.015)
        else:
            os.write(1, line)
            time.sleep(.04)
    os.write(2, b'fixture diagnostic only\n')
    if case == 'ignore-term':
        time.sleep(60)


if __name__ == '__main__':
    main()
