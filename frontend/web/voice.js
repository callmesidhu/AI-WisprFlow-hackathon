(() => {
  let capture, generation = 0, player, finish, primed = false;
  function closeCapture() {
    if(window.AshaMic){window.AshaMic.abort();}
    generation++;
    if (!capture) return;
    const {stream, context} = capture;
    stream.getTracks().forEach(track => track.stop());
    if (context.state !== "closed") context.close().catch(() => {});
    capture = undefined;
  }
  async function start() {
    closeCapture();
    if(window.AshaMic){
      const version=generation;
      return new Promise((resolve,reject)=>{
        window.ashaMicReady=ok=>{
          window.ashaMicReady=undefined;
          if(ok && version===generation)resolve();
          else {window.AshaMic.abort();reject(Error("Android microphone unavailable."));}
        };
        window.AshaMic.request();
      });
    }
    const epoch = generation;
    if (!navigator.mediaDevices || !window.isSecureContext) throw Error("Microphone requires HTTPS or localhost.");
    const stream = await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:true,noiseSuppression:true}});
    if (epoch !== generation) { stream.getTracks().forEach(track => track.stop()); throw Error("Recording canceled."); }
    try {
      const context = new AudioContext({sampleRate:16000});
      capture = {stream, context, blocks:[], level:0, updated:0};
      await context.audioWorklet.addModule("/pcm-worklet.js");
      if (generation !== epoch) throw Error("Recording canceled.");
      const source = context.createMediaStreamSource(stream);
      const node = new AudioWorkletNode(context,"notebook-capture");
      node.port.onmessage = ({data}) => {
        if (!capture || epoch !== generation || capture.blocks.length >= 295) return;
        capture.blocks.push(data);
        let energy = 0;
        for (const value of data) energy += value * value;
        capture.level = Math.sqrt(energy/data.length)/32768;
        capture.updated = performance.now();
      };
      source.connect(node);
      node.connect(context.destination); // The processor emits silence.
      await context.resume();
    } catch (error) {
      stream.getTracks().forEach(track => track.stop());
      if (epoch === generation) closeCapture();
      throw error;
    }
  }
  function stop() {
    if(window.AshaMic)return Uint8Array.from(atob(window.AshaMic.finish()),c=>c.charCodeAt(0));
    const blocks = capture?.blocks || [];
    closeCapture();
    const count = blocks.reduce((n,block) => n + block.length,0);
    const data = new ArrayBuffer(44 + count*2);
    const header = new DataView(data);
    function tag(offset,text) { for (let i=0;i<text.length;i++) header.setUint8(offset+i,text.charCodeAt(i)); }
    tag(0,"RIFF"); header.setUint32(4,36+count*2,true); tag(8,"WAVE"); tag(12,"fmt ");
    header.setUint32(16,16,true); header.setUint16(20,1,true); header.setUint16(22,1,true);
    header.setUint32(24,16000,true); header.setUint32(28,32000,true); header.setUint16(32,2,true);
    header.setUint16(34,16,true); tag(36,"data"); header.setUint32(40,count*2,true);
    const pcm = new Int16Array(data,44);
    let pos = 0;
    for (const block of blocks) { pcm.set(block,pos); pos += block.length; }
    return new Uint8Array(data);
  }
  function silence() {
    player?.pause();
    if (finish) finish();
  }
  function prime() {
    if (primed || finish) return;
    player ??= new Audio();
    // Play a tiny silent clip from the tap so later replies can reuse the
    // activated audio element, even when synthesis finishes asynchronously.
    player.src = "data:audio/wav;base64,UklGRkQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YSAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==";
    player.play().then(() => { primed = true; }).catch(() => {});
  }
  function play(bytes) {
    silence();
    const url = URL.createObjectURL(new Blob([bytes],{type:"audio/wav"}));
    player ??= new Audio();
    player.src = url;
    return new Promise((resolve,reject) => {
      let complete = false;
      function end(error) {
        if (complete) return;
        complete = true;
        URL.revokeObjectURL(url);
        player.onended = null;
        player.onerror = null;
        finish = undefined;
        error ? reject(error) : resolve();
      }
      finish = () => end();
      player.onended = finish;
      player.onerror = () => end(Error("Playback unavailable."));
      player.play().catch(end);
    });
  }
  function level() {
    if (document.hidden) return -2;
    if (window.AshaMic) return window.AshaMic.level ? window.AshaMic.level() : -1;
    return capture && performance.now()-capture.updated < 350 ? capture.level : 0;
  }
  window.ashaVoice = {start,stop,closeCapture,play,silence,level,prime};
  window.addEventListener("pagehide",() => {closeCapture(); silence();});
})();
