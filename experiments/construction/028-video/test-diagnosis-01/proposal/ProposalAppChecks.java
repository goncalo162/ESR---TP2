package pt.uminho.esr.ott.app;
public class ProposalAppChecks {
 public static void main(String[] args) throws Exception {
  var test = new ClientRuntimeTest();
  test.I07_authoritativeContextContinuesThroughCatalogOscillationUntilLeaseExpires();
  test.I07_catalogWithdrawalAndNewAnnouncementRecoverWithTheSameGrant();
  test.I07_queuedUiFromWithdrawnContextCannotPresentAnOldFrameAfterRecovery();
  System.out.println("PROPOSAL_APP_CHECKS_PASS new_authority_mode=true legacy_I07=true lease_guard=true old_callback_guard=true");
 }
}
