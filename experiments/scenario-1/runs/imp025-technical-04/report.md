# V-025-B capture analysis

Status: FAIL

PCAP-derived counters,not independent application counters.
No human/Test/G-CORE acceptance is inferred.

- W1: interior missing frame SR
- W1: interior missing frame RC1
- W2: incomplete/inconsistent interior frame 1190
- W2: interior missing frame RC2
- W2: incomplete/inconsistent interior frame 1190
- W2: key mismatch/duplicate (1190, 0)
- W2: key mismatch/duplicate (1297, 0)
- W2: key mismatch/duplicate (1297, 1)
- W2: key mismatch/duplicate (1297, 2)
- W2: key mismatch/duplicate (1297, 3)
- W2: key mismatch/duplicate (1297, 4)
- W2: key mismatch/duplicate (1297, 5)
- W2: key mismatch/duplicate (1297, 6)
- W2: key mismatch/duplicate (1297, 7)
- W2: key mismatch/duplicate (1297, 8)
- W3: incomplete/inconsistent interior frame 1788
- W3: key mismatch/duplicate (1788, 2)
- W3: key mismatch/duplicate (1788, 3)
- W3: key mismatch/duplicate (1788, 4)
- W3: key mismatch/duplicate (1788, 5)
- W3: key mismatch/duplicate (1788, 6)
- W3: key mismatch/duplicate (1788, 7)
- W3: key mismatch/duplicate (1788, 8)

## Collection/cleanup

{
  "status": "FAIL",
  "failure": "Capture analysis FAIL:W1: interior missing frame SR;W1: interior missing frame RC1;W2: incomplete/inconsistent interior frame 1190",
  "capture_analysis_only": true,
  "full_G_CORE": "pending session-removal/human/Test validation",
  "Test_approved": false,
  "review": "pending Denji"
}
