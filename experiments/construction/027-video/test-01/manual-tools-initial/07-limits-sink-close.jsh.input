try
{
    Scenario.origin(expectedJarUri);
    try(Scenario s = new Scenario(8))
    {
        byte[] frame = Scenario.bytes(1137);
        long lower = Long.MAX_VALUE - 511;
        s.put(Long.MAX_VALUE, frame, 0);
        Scenario.ensure(s.put(lower, frame, 0).disposition() == Disposition.ACCEPTED, "lower boundary was rejected");
        Scenario.ensure(s.put(lower - 1, frame, 0).reason() == Reason.STALE_SEQUENCE, "below-window sequence admitted");
        System.out.println("WINDOW_MAX high=" + s.assembler.snapshot().high().orElseThrow() + " lower=" + s.assembler.snapshot().lower().orElseThrow() + " pending=" + s.pending() + " belowLower=STALE_SEQUENCE");
        s.assembler.close();
        Scenario.ensure(s.assembler.snapshot().reservedBytes() == 0 && s.assembler.nextDeadline().isEmpty(), "close did not clear");
        System.out.println("CLOSE phase=" + s.assembler.snapshot().phase() + " bytes=0 nextDeadline=EMPTY");
    }
    try(Scenario s = new Scenario(8))
    {
        s.onOffer = frame -> OfferResult.REFUSED;
        s.put(0, new byte[]{1}, 0);
        s.put(0, new byte[]{1}, 0);
        s.tick();
        Scenario.ensure(s.assembler.snapshot().metrics().attempts() == 1 && s.assembler.snapshot().metrics().refused() == 1, "refusal retried");
        Scenario.ensure(s.assembler.snapshot().metrics().admitted() == 0, "refusal counted as admission");
        System.out.println("SINK_REFUSED attempts=1 refused=1 admitted=0 noRetry=true");
    }
    try(Scenario s = new Scenario(8))
    {
        s.put(10, Scenario.bytes(1137), 0);
        s.put(11, new byte[]{11}, 0);
        AtomicReference<Throwable> caught = new AtomicReference<>();
        s.onOffer = frame ->
        {
            try
            {
                s.assembler.advanceTime(s.handle);
            }
            catch(IllegalStateException reentry)
            {
                caught.set(reentry);
            }
            return OfferResult.ADMITTED;
        };
        Throwable outer = null;
        try
        {
            s.put(10, Scenario.bytes(1137), 1);
        }
        catch(IllegalStateException failure)
        {
            outer = failure;
        }
        Scenario.ensure(outer != null && outer == caught.get() && outer == s.assembler.failure().orElseThrow(), "swallowed reentry did not preserve primary");
        Scenario.ensure(s.offeredSequences().equals(List.of(10L)) && s.assembler.snapshot().phase() == Phase.FAILED, "outer drain continued after poison");
        s.assembler.close();
        Scenario.ensure(s.assembler.failure().orElseThrow() == outer, "close replaced primary");
        System.out.println("REENTRANCY innerCaught=true primaryStable=true phase=FAILED offered=" + s.offeredSequences() + " bytes=" + s.assembler.snapshot().reservedBytes());
    }
    System.out.println("FA_SCRIPT_PASS stage=7");
}
catch(Throwable failure)
{
    System.out.println("FA_SCRIPT_FAIL stage=7 cause=" + failure);
    failure.printStackTrace(System.out);
}
/exit
