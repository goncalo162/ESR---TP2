try
{
    Scenario.origin(expectedJarUri);
    try(Scenario s = new Scenario(8))
    {
        s.put(10, Scenario.bytes(1137), 0);
        s.clock.now = 10_000_000;
        s.put(11, new byte[]{11}, 0);
        Scenario.ensure(s.offered.isEmpty() && s.assembler.snapshot().ready() == 1, "higher READY did not wait");
        System.out.println("ORDER beforeTick pending=" + s.pending() + " READY=" + s.assembler.snapshot().ready() + " offered=" + s.offeredSequences());
        s.clock.now = Scenario.D;
        s.tick();
        Scenario.ensure(s.offeredSequences().equals(List.of(11L)), "younger READY was not released after head timeout");
        System.out.println("ORDER afterTick timeoutCount=" + s.count(Reason.FRAME_TIMEOUT) + " offered=" + s.offeredSequences() + " pending=" + s.pending());
    }
    try(Scenario s = new Scenario(8))
    {
        byte[] frame = Scenario.bytes(1137);
        s.put(11, frame, 0);
        s.clock.now = 10_000_000;
        s.put(10, frame, 0);
        s.put(11, frame, 1);
        s.clock.now = Scenario.D;
        s.tick();
        Scenario.ensure(s.offered.isEmpty(), "expired READY escaped");
        Scenario.ensure(s.count(Reason.ORDER_WAIT_EXPIRED) == 1, "READY retention was extended");
        Scenario.ensure(s.pending().equals(List.of(10L)), "younger PARTIAL should still be resident");
        System.out.println("READY_OWN_DEADLINE orderWaitExpired=" + s.count(Reason.ORDER_WAIT_EXPIRED) + " pending=" + s.pending() + " offered=" + s.offeredSequences() + " nextRemainingNs=" + s.assembler.nextDeadline().orElseThrow().remainingNanos(s.clock.now));
    }
    System.out.println("FA_SCRIPT_PASS stage=4");
}
catch(Throwable failure)
{
    System.out.println("FA_SCRIPT_FAIL stage=4 cause=" + failure);
    failure.printStackTrace(System.out);
}
/exit
