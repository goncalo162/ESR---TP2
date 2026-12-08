# V-025-B capture analysis

Status: FAIL

PCAP-derived counters,not independent application counters.
No human/Test/G-CORE acceptance is inferred.

- W1: interior missing frame RC1
- W1: key mismatch/duplicate (601, 0)
- W1: key mismatch/duplicate (601, 1)
- W1: key mismatch/duplicate (601, 2)
- W1: key mismatch/duplicate (601, 3)
- W1: key mismatch/duplicate (601, 4)
- W1: key mismatch/duplicate (601, 5)
- W1: key mismatch/duplicate (601, 6)
- W2: interior missing frame SR
- W2: interior missing frame RC1
- W2: interior missing frame RC2
- W3: interior missing frame RC2
- W3: key mismatch/duplicate (1887, 0)
- W3: key mismatch/duplicate (1887, 1)
- W3: key mismatch/duplicate (1887, 2)
- W3: key mismatch/duplicate (1887, 3)
- W3: key mismatch/duplicate (1887, 4)
- W3: key mismatch/duplicate (1887, 5)
- W3: key mismatch/duplicate (1887, 6)
- W3: key mismatch/duplicate (1887, 7)
- W3: key mismatch/duplicate (1887, 8)
- W3: key mismatch/duplicate (1887, 9)
- W3: key mismatch/duplicate (1887, 10)
- W3: key mismatch/duplicate (1887, 11)

## Collection/cleanup

{
  "status": "FAIL",
  "failure": "Capture analysis FAIL:W1: interior missing frame RC1;W1: key mismatch/duplicate (601, 0);W1: key mismatch/duplicate (601, 1)",
  "capture_analysis_only": true,
  "full_G_CORE": "pending session-removal/human/Test validation",
  "Test_approved": false,
  "review": "pending Denji"
}
