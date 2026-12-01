try
{
    Scenario.origin(expectedJarUri);
    try(Scenario s = new Scenario(8))
    {
        s.put(10, Scenario.bytes(1137), 0);
        Deadline deadline = s.assembler.nextDeadline().orElseThrow();
        System.out.println("IDLE initial pending=" + s.pending() + " bytes=" + s.assembler.snapshot().reservedBytes() + " began=" + deadline.beganNanos() + " durationNs=" + deadline.durationNanos());
        s.clock.now = Scenario.D - 1;
        s.tick();
        Scenario.ensure(s.assembler.snapshot().assemblies() == 1, "expired before D");
        Scenario.ensure(deadline.remainingNanos(s.clock.now) == 1, "wrong remaining time");
        System.out.println("IDLE at=D-1 pending=" + s.pending() + " remainingNs=" + deadline.remainingNanos(s.clock.now));
        s.clock.now = Scenario.D;
        s.tick();
        Scenario.ensure(s.assembler.snapshot().assemblies() == 0, "did not expire at D without new accept");
        Scenario.ensure(s.assembler.snapshot().metrics().acceptedPackets() == 1, "unexpected accept after first fragment");
        Scenario.ensure(s.count(Reason.FRAME_TIMEOUT) == 1, "missing timeout");
        Scenario.ensure(s.assembler.nextDeadline().isEmpty(), "deadline was rearmed");
        System.out.println("IDLE at=D acceptedPackets=1 pending=" + s.pending() + " bytes=" + s.assembler.snapshot().reservedBytes() + " timeoutCount=" + s.count(Reason.FRAME_TIMEOUT) + " nextDeadline=EMPTY offered=" + s.offeredSequences());
    }
    System.out.println("FA_SCRIPT_PASS stage=3");
}
catch(Throwable failure)
{
    System.out.println("FA_SCRIPT_FAIL stage=3 cause=" + failure);
    failure.printStackTrace(System.out);
}
/exit
