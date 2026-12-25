#!/bin/bash
# words.sh <scratch>: voiceover.wav -> words.json with WhisperX (int8, cpu). Models and whisperx live in the scratch folder.
S=$1; D=$(cd "$(dirname "$0")" && pwd); export HF_HOME=$S/hf TORCH_HOME=$S/torch HF_HUB_DISABLE_TELEMETRY=1 HF_HUB_DISABLE_XET=1 PYANNOTE_METRICS_ENABLED=0 NLTK_DATA=$S/nltk
[ -f "$S/wxout/voiceover.json" ] && [ "$S/wxout/voiceover.json" -nt "$D/voiceover.wav" ] || "$S/wxv/bin/whisperx" "$D/voiceover.wav" --model base.en --compute_type int8 --device cpu --language en --vad_method pyannote --output_format json --output_dir "$S/wxout" || exit 1
python3 - "$S/wxout/voiceover.json" "$D/words.json" <<'P'
import json,sys
W=[dict(word=w['word'],start=w['start'],end=w['end']) for s in json.load(open(sys.argv[1]))['segments'] for w in s['words']]
json.dump(dict(source='WhisperX base.en, int8, cpu',words=W),open(sys.argv[2],'w'),indent=1); print(len(W),'words, last ends',W[-1]['end'])
P
