try
{
    Scenario.origin(expectedJarUri);
    try(Scenario s = new Scenario(8))
    {
        s.put(1, new byte[]{1}, 0);
        s.put(2, Scenario.bytes(1137), 0);
        ContextHandle old = s.handle;
        s.install(1, Scenario.EPOCH);
        Snapshot before = s.assembler.snapshot();
        int reads = s.clock.reads;
        s.clock.now = 1_000_000_000;
        StepResult staleTick = s.assembler.advanceTime(old);
        StepResult stalePacket = s.assembler.accept(old, null);
        Scenario.ensure(staleTick.reason() == Reason.STALE_CONTEXT && stalePacket.reason() == Reason.STALE_CONTEXT, "old handle became current");
        Scenario.ensure(s.clock.reads == reads && s.assembler.snapshot() == before, "old context touched clock/state");
        Scenario.ensure(s.put(2, Scenario.bytes(1137), 1).reason() == Reason.FINALIZED, "rebind reopened old assembly");
        Scenario.ensure(s.put(1, new byte[]{1}, 0).reason() == Reason.ALREADY_OFFERED, "rebind reset offered watermark");
        System.out.println("SAME_EPOCH oldTick=STALE_CONTEXT oldPacket=STALE_CONTEXT oldClockReadDelta=0 oldSnapshotUnchanged=true seq2=FINALIZED seq1=ALREADY_OFFERED high=" + s.assembler.snapshot().high().orElseThrow());
        s.install(2, Scenario.NEXT_EPOCH);
        Scenario.ensure(s.assembler.snapshot().high().isEmpty(), "trusted new epoch did not clear horizon");
        s.put(0, new byte[]{7}, 0);
        Scenario.ensure(s.offeredSequences().equals(List.of(1L, 0L)), "new epoch could not begin at zero");
        System.out.println("NEW_EPOCH old=" + Scenario.EPOCH + " new=" + s.epoch + " currentHigh=" + s.assembler.snapshot().high().orElseThrow() + " offeredAcrossEpochs=" + s.offeredSequences());
    }
    System.out.println("FA_SCRIPT_PASS stage=6");
}
catch(Throwable failure)
{
    System.out.println("FA_SCRIPT_FAIL stage=6 cause=" + failure);
    failure.printStackTrace(System.out);
}
/exit
