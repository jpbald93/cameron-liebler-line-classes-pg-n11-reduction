#!/bin/bash
cd "$(dirname "$0")"
P=prompt_review_v12_delta4.txt
D=/home/work/.genteam/agents/agent_r7dvtqfv8ctz/AFM/tools/dispatch.py
python3 $D --model gpt-6.2-astra --effort high --prompt $P --out DELTA8_ASTRA.md --max-tokens 16000 > log_delta5_astra.txt 2>&1 &
A=$!
python3 $D --model claude-fable-5-2 --effort low --prompt $P --out DELTA8_FABLE52.md --max-tokens 20000 > log_delta5_fable52.txt 2>&1 &
F=$!
python3 $D --model grok-4.6 --effort high --prompt $P --out DELTA8_GROK.md --max-tokens 16000 > log_delta5_grok.txt 2>&1 &
G=$!
echo "start $(date -u +%FT%TZ)" > round8_times.txt
wait $A; echo "end $(date -u +%FT%TZ) astra rc=$?" >> round8_times.txt
wait $F; echo "end $(date -u +%FT%TZ) fable52 rc=$?" >> round8_times.txt
wait $G; echo "end $(date -u +%FT%TZ) grok rc=$?" >> round8_times.txt
echo DONE8
