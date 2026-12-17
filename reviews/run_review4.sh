#!/bin/bash
cd "$(dirname "$0")"
P=prompt_review_v11_full.txt
D=/home/work/.genteam/agents/agent_r7dvtqfv8ctz/AFM/tools/dispatch.py
echo "start $(date -u +%FT%TZ) astra" >> round4_times.txt
python3 $D --model gpt-6.2-astra --effort high --prompt $P --out REVIEW4_ASTRA.md --max-tokens 24000 > log_rev4_astra.txt 2>&1 &
A=$!
echo "start $(date -u +%FT%TZ) fable52" >> round4_times.txt
python3 $D --model claude-fable-5-2 --effort medium --prompt $P --out REVIEW4_FABLE52.md --max-tokens 24000 > log_rev4_fable52.txt 2>&1 &
F=$!
echo "start $(date -u +%FT%TZ) neon" >> round4_times.txt
python3 $D --model gemini-4-neon --effort medium --prompt $P --out REVIEW4_NEON.md --max-tokens 24000 > log_rev4_neon.txt 2>&1 &
N=$!
wait $A; echo "end $(date -u +%FT%TZ) astra rc=$?" >> round4_times.txt
wait $F; echo "end $(date -u +%FT%TZ) fable52 rc=$?" >> round4_times.txt
wait $N; echo "end $(date -u +%FT%TZ) neon rc=$?" >> round4_times.txt
echo DONE
