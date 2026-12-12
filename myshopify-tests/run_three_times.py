import subprocess
import sys

codes = []
for run in range(1, 4):
    print(f"\n===== RUN {run} of 3 =====")
    codes.append(subprocess.call(
        [sys.executable, "-m", "pytest", "-v", "-rs",
         f"--html=reports/report_run{run}.html", f"--output=test-results/run{run}"]))

print("\nExit codes (0 = all passed or skipped):", codes)
print("Compare the three reports test by test, including skips.")
sys.exit(max(codes))
