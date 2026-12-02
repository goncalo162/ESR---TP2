# IMP-023 — oráculos de Implement

Último clean verify JDK21:1709/0/0/0,33XML;1686 históricos+23 novos.
I23/G-GUI e prova humana dos quatro conteúdos aprovados pendentes. Não é aprovação de Test.

| Caso | Evidência | Estado |
| --- | --- | --- |
| I01 | `I01_I03_admissionAndReleaseAreCommittedOnOwnerBeforeReceipt` | PASS_AUTOMATED |
| I02 | `I02_admissionDoesNotAuthorizeBeforeUpstreamAck` | PASS_AUTOMATED |
| I03 | `I01_I03_admissionAndReleaseAreCommittedOnOwnerBeforeReceipt` | PASS_AUTOMATED |
| I04 | `I04_duplicateAdmissionAndStaleReleasePreserveIntention` | PASS_AUTOMATED |
| I05 | `I05_snapshotPreviousConstructorsRemainCompatible`; `compatibleEventAndSnapshotConstructorsRemainAvailable` | PASS_AUTOMATED |
| I06 | `I06_ownerRevocationRejectsCapturedDataBeforeNotificationIsConsumed`; `I06_I10_capturedEnvelopeIsImmutableAndDecodedByRealPresenter` | PASS_AUTOMATED |
| I07 | `I07_expirationWithoutDatagramsAndSameEpochWatermark`; `I07_readyAndIncompleteFramesExpireWithoutAnotherDatagram`; `I07_grantExpiresWithoutOwnerPublicationOrNewTraffic` | PASS_AUTOMATED |
| I08 | `I08_maxSequenceTraversesTheCapturedContextWithoutWrap`; `I08_oldGrantDoesNotAcquireNewSelectionWithSameStreamAndEpoch`; `F10_maxSequenceOffersOnceAndOnlyTrustedEpochRestarts`; `F13_hugeJumpAndLowerBoundaryAtMaxRemainFinite`; `U07_maxSequenceAndSameEpochRebindDoNotWrapOrReplay` | PASS_AUTOMATED |
| I09 | `unauthorizedUpstreamStaleEpochAndDuplicateProduceNoFanout`; `F02_malformedWireStopsAtRealCodecBeforeAnyAssemblerReservation`; `sourceRelayTwoSinksLoopbackAndRejectsUnauthorizedAndStaleEpoch` | PASS_AUTOMATED |
| I10 | `I06_I10_capturedEnvelopeIsImmutableAndDecodedByRealPresenter`; `F01_allThreeFragmentPermutationsRecoverIndependentBytes`; `F03_duplicatesNeverExtendDeadlineOrRepeatOutput` | PASS_AUTOMATED |
| I11 | `I11_I12_boundedQueueAndStopDoNotWaitForDataDrain`; `crossStreamSharedFifoDropsOldestAndAttributesLossToRemovedStream`; `F12_eightMaximumBuffersRespectPayloadReservation` | PASS_AUTOMATED |
| I12 | `I11_I12_boundedQueueAndStopDoNotWaitForDataDrain`; `saturatedSessionDoesNotBlockAnotherOutputOrTcpControlResponse` | PASS_AUTOMATED |
| I13 | `I13_headlessDoesNotClaimGuiAndStopRemovesActualReference` | PASS_AUTOMATED |
| I14 | `I14_ownerRejectionDoesNotFabricateReleaseBeforeCleanup`; `I14_unknownStreamIsRefusedWithoutIntentionOrGrant` | PASS_AUTOMATED |
| I15 | `I15_fatalCleanupCallbackCannotHidePrimaryOrSecondary`; `I15_runtimeSecondaryIsAlsoPreserved`; `U12_U17_presenterReadIOExceptionAndRuntimeCleanupMustFail`; `U12_U17_presenterReadIOExceptionAndErrorCleanupMustFail`; `U12_presenterReadIOExceptionWithSuccessfulCleanupRemainsRecoverable` | PASS_AUTOMATED |
| I16 | `p02P03DemandGatedEmissionPauseResumeAndNoUnlimitedCatchUp(Path)`; `p12P14LoopMonotonicityAndEofIsolation(Path)`; `m13CleanupWriterBlockClosesWithinRemainingGlobalBudget`; `m13CleanupWriterFailureCannotPublishPrematureFinalExit` | PASS_AUTOMATED |
| I17 | `I17_I19_I20_I24_realProcessesFourStreamsSelectionStopAndCleanup` | PASS_AUTOMATED_FIXTURES |
| I18 | `I18_I19_oneWireCopyPerSharedEdgeAndLastConsumerPrunes(Path)` | PASS_AUTOMATED |
| I19 | `I19_releasePreservesAnotherConsumerAndStream`; `I17_I19_I20_I24_realProcessesFourStreamsSelectionStopAndCleanup`; `I18_I19_oneWireCopyPerSharedEdgeAndLastConsumerPrunes(Path)` | PASS_AUTOMATED |
| I20 | `I17_I19_I20_I24_realProcessesFourStreamsSelectionStopAndCleanup` | PASS_AUTOMATED_FIXTURES |
| I21 | `I21_I22_realRelayDeathsRecoverVideoDirectlyWithoutBootstrapOrNewPlay` | PASS_AUTOMATED_FIXTURES |
| I22 | `I21_I22_realRelayDeathsRecoverVideoDirectlyWithoutBootstrapOrNewPlay` | PASS_AUTOMATED_FIXTURES |
| I23 | Manual humano pela composição real, ainda não executado | PENDING_HUMAN_REAL_TCP_UDP_APPROVED_MEDIA |
| I24 | `I24_shutdownWaitsForReleaseAndTerminatesBothPhysicalWorkers`; `I17_I19_I20_I24_realProcessesFourStreamsSelectionStopAndCleanup`; `I24_loopEofMustNotPreventCleanupOfTheReplacementHandle(Path)`; `p19FatalDoesNotPinZeroBudgetAndBlockedWorkerIsNotClosedConcurrently(Path)`; `U18_globalDeadlineCannotFreeStalledDecode`; `U18_viewCloseFailureCannotClaimPhysicalCleanup` | PASS_AUTOMATED |

[Nomes/XML/fontes e limites](I01-I24-results.json), [processos reais](process-evidence.json), [regressão](regression-03/result.json).
Fixtures de biblioteca/portas controladas não contam como a prova integrada; os casos de processos usam a App real. Não se alteraram testes históricos.
TASK-020/LOCAL-01 abertas; R17 inicial sem causa conhecida. Sem Test/fecho/commits/push/outro IMP.
