try
{
    Scenario.origin(expectedJarUri);
    try(Scenario s = new Scenario(8))
    {
        byte[] expected = Scenario.bytes(1137);
        s.put(7, expected, 1);
        System.out.println("REORDER afterLastFragment offered=" + s.offeredSequences() + " pending=" + s.pending());
        Scenario.ensure(s.offered.isEmpty(), "partial frame escaped");
        s.put(7, expected, 0);
        Frame frame = s.offered.getFirst();
        Scenario.ensure(s.offeredSequences().equals(List.of(7L)), "unexpected output order");
        Scenario.ensure(Arrays.equals(expected, frame.bytes()), "reassembled bytes differ");
        frame.bytes()[0] ^= 1;
        Scenario.ensure(Arrays.equals(expected, frame.bytes()), "output bytes are mutable");
        System.out.println("REORDER order=" + s.offeredSequences() + " bytesEqual=true immutableCopy=true length=" + frame.bytes().length + " sha256=" + Scenario.hash(frame.bytes()));
    }
    System.out.println("FA_SCRIPT_PASS stage=2");
}
catch(Throwable failure)
{
    System.out.println("FA_SCRIPT_FAIL stage=2 cause=" + failure);
    failure.printStackTrace(System.out);
}
/exit
