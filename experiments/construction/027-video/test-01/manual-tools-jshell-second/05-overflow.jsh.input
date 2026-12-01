try
{
    Scenario.origin(expectedJarUri);
    try(Scenario s = new Scenario(2))
    {
        byte[] frame = Scenario.bytes(1137);
        s.put(20, frame, 0);
        s.put(10, frame, 0);
        s.put(20, frame, 0);
        s.put(30, frame, 0);
        Scenario.ensure(s.pending().equals(List.of(10L, 30L)), "equal-age eviction did not preserve admission order");
        Scenario.ensure(s.count(Reason.REASSEMBLY_OVERFLOW) == 1, "wrong overflow count");
        Scenario.ensure(s.assembler.snapshot().reservedBytes() == 2274, "reservation exceeds C");
        System.out.println("OVERFLOW C=2 admissionOrder=[20,10] duplicate20ThenNew30=true evicted=20 pending=" + s.pending() + " bytes=" + s.assembler.snapshot().reservedBytes() + " overflowCount=" + s.count(Reason.REASSEMBLY_OVERFLOW));
    }
    try(Scenario s = new Scenario(2))
    {
        s.put(10, Scenario.bytes(1137), 0);
        s.clock.now = 10_000_000;
        s.put(11, new byte[]{11}, 0);
        s.clock.now = Scenario.D;
        s.put(12, Scenario.bytes(1137), 0);
        Scenario.ensure(s.count(Reason.REASSEMBLY_OVERFLOW) == 0, "overflow happened before maintenance/drain");
        Scenario.ensure(s.offeredSequences().equals(List.of(11L)) && s.pending().equals(List.of(12L)), "wrong M-D-O order");
        System.out.println("MAINTENANCE_DRAIN_OVERFLOW timeoutCount=" + s.count(Reason.FRAME_TIMEOUT) + " offered=" + s.offeredSequences() + " pending=" + s.pending() + " overflowCount=" + s.count(Reason.REASSEMBLY_OVERFLOW));
    }
    System.out.println("FA_SCRIPT_PASS stage=5");
}
catch(Throwable failure)
{
    System.out.println("FA_SCRIPT_FAIL stage=5 cause=" + failure);
    failure.printStackTrace(System.out);
}
/exit
