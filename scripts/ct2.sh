#!/usr/bin/env bash
# Starts the cross-test in the background on the VM (survives a dropped SSH session) and shows status.
cd /opt/crosstest 2>/dev/null || mkdir -p /opt/crosstest
if [ -s /opt/crosstest/crosstest_result.json ]; then echo DONE; cat /opt/crosstest/run.log 2>/dev/null | tail -15; exit 0; fi
if pgrep -f "score.py" >/dev/null; then echo RUNNING; tail -5 /opt/crosstest/run.log 2>/dev/null; ls -la /opt/crosstest; exit 0; fi
curl -sfL https://raw.githubusercontent.com/defisensei-maxxing/telegraph-coa-evaluator/7eacf04715e468321cbcab9e3b8ef1ab0061b7c8/scripts/crosstest/run.sh -o /opt/crosstest/run.sh
nohup bash /opt/crosstest/run.sh 7eacf04715e468321cbcab9e3b8ef1ab0061b7c8 > /opt/crosstest/run.log 2>&1 &
echo STARTED
