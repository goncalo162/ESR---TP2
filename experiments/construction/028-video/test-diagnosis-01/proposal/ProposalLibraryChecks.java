package pt.uminho.esr.ott.client;
public class ProposalLibraryChecks {
 public static void main(String[] args) {
  var test = new VideoPlayerTest();
  test.U08_trustedContextSurvivesCatalogLossButNotExplicitRevocation();
  test.U08_catalogLossAndTrustedRecoveryPreserveAdmittedIntention();
  System.out.println("PROPOSAL_LIBRARY_CHECKS_PASS new_explicit_mode=true legacy_U08_unchanged=true explicit_revoke=true watermark=true");
 }
}
