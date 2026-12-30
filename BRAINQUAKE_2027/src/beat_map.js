// Every timing in the film goes through at(): "musical seconds" (120 BPM) mapped onto the real beats of the track.
import map from '../assets/audio/beat_map.json';
const b=map.beats;
export const at=s=>{const x=s*2,i=Math.max(0,Math.min(b.length-2,Math.floor(x)));return b[i]+(b[i+1]-b[i])*(x-i)};
export const DUR=at(75);
