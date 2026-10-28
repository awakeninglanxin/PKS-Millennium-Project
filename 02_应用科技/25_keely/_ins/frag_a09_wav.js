
  /* =====================================================================
     ④-b 音频自检 + WAV 导出（2026-10-17 老师要求）
     ---------------------------------------------------------------------
     为什么要独立做一遍离线合成：
       网页出声要同时满足【浏览器自动播放策略 / 标签页未静音 / 系统音量 /
       输出设备正确 / 预览容器肯放声】五件事，任何一件不满足都表现为
       "点了没声"，而从页面内部根本分不清是哪一件。
       把同一套频率与声像直接写成 WAV，就能【把页面从嫌疑名单里摘出去】：
       WAV 有声音 ⇒ 页面链路要查；WAV 也没声音 ⇒ 是机器/播放器的事。
     ★ 频率与左右增益一律取自 mixGains()，与实时播放共用同一份公式，
       不另抄一遍 —— 否则"听的是一个数、导出的是另一个数"。
     ===================================================================== */

  /* 归一化与声像增益：实时播放与导出共用 */
  function mixGains(m){
    var nAct=m.rows.length, wts=[], sumQ=0, i, r0, w0;
    for(i=0;i<nAct;i++){
      r0=m.rows[i];
      w0=(m.tauMax/Math.max(r0.dL,1e-3)+m.tauMax/Math.max(r0.dR,1e-3))/2;
      wts.push(w0); sumQ+=2*w0*w0;          /* 单声道时 L=R=w ⇒ Σ(L²+R²) = Σ2w² */
    }
    var TARGET=0.30;                        /* 混音目标 RMS（≈ −10.5 dBFS @音量 100%） */
    var norm=nAct?TARGET/Math.sqrt(Math.max(sumQ,1e-12)):0;
    var kL=[], kR=[];
    for(i=0;i<nAct;i++){
      r0=m.rows[i]; w0=wts[i];
      var a,b;
      if(EAR.mono){ a=w0*norm; b=w0*norm; }
      else{
        var d=r0.dL-r0.dR;
        var ph=2*Math.PI*r0.f*d/C_AIR;
        if(r0.f<700){
          /* 低频定位靠 ITD ⇒ 用相位差转成等效幅度差（上限 ±45%） */
          var dd=0.45*Math.cos(ph);
          a=w0*norm*(1+dd); b=w0*norm*(1-dd);
        }else{
          /* 高频定位靠头影 ILD ⇒ 直接用 1/r 差（与 w 同一 tauMax 口径） */
          a=(m.tauMax/Math.max(r0.dL,1e-3))*norm;
          b=(m.tauMax/Math.max(r0.dR,1e-3))*norm;
        }
      }
      kL.push(Math.min(1,a)); kR.push(Math.min(1,b));
    }
    return {kL:kL, kR:kR, nAct:nAct, norm:norm};
  }

  /* 当前声源组「公共复位周期」，单位 = 基频周期 T₀。返回 0 = 含无理比，无精确公共周期 */
  function commonCyclesEar(){
    var m=measure(), d=1, i;
    for(i=0;i<m.rows.length;i++){
      var fr=toFrac(m.rows[i].s.r);
      if(!fr) return 0;
      var q=fr.d/gcd(fr.n,fr.d);
      d=d/gcd(d,q)*q;
      if(d>4800) return 0;                  /* 分母太大 ⇒ 长到没有实用意义 */
    }
    return d;
  }

  /* 离线合成：与 buildAudio 的稳态输出等价（正弦 + 定值左右增益），
     不模拟压缩器与混响（导出的是"干声"，老师要的是可比对的两个周期） */
  function renderMix(cycles){
    var m=measure(), G=mixGains(m), f0=EAR.f0, sr=48000;
    var T=cycles/f0, N=Math.max(128,Math.round(T*sr)), i, n;
    T=N/sr;                                  /* 以采样点为准，回填真实时长 */
    var L=new Float32Array(N), R=new Float32Array(N);
    for(i=0;i<m.rows.length;i++){
      var w=2*Math.PI*m.rows[i].f, aL=G.kL[i], aR=G.kR[i];
      for(n=0;n<N;n++){
        var s=Math.sin(w*(n/sr));
        L[n]+=aL*s; R[n]+=aR*s;
      }
    }
    /* 电平：先量，再按需要只降不升（保 RMS 口径，峰值过 0.98 才压） */
    var ss=0, pk=0;
    for(n=0;n<N;n++){
      ss+=L[n]*L[n]+R[n]*R[n];
      var av=Math.max(Math.abs(L[n]),Math.abs(R[n]));
      if(av>pk)pk=av;
    }
    var rms=Math.sqrt(ss/(2*N));
    var g=1;
    if(pk>0.98) g=0.98/pk;
    if(g!==1) for(n=0;n<N;n++){ L[n]*=g; R[n]*=g; }
    rms*=g; pk*=g;

    /* 接缝残差：每个分音在 T 内走过的周期数偏离整数的最大角度 */
    var resid=0;
    for(i=0;i<m.rows.length;i++){
      var x=m.rows[i].f*T, d0=Math.abs(x-Math.round(x));
      if(d0>resid) resid=d0;
    }
    resid*=360;
    var cc=commonCyclesEar();
    var seamless=(resid<1.5);

    var info=cycles+' T₀ = '+(T*1000).toFixed(2)+' ms · '+N+' 点 · '+(sr/1000)+' kHz · '+
      'RMS '+rms.toFixed(3)+' ('+(20*Math.log10(Math.max(rms,1e-9))).toFixed(1)+' dBFS) · '+
      '峰值 '+pk.toFixed(2)+' · '+
      (seamless?('接缝 '+resid.toFixed(1)+'°（可无缝循环）')
               :('接缝 '+resid.toFixed(0)+'°（非无缝'+(cc?('，需 '+cc+' T₀'):'')+'）'));
    var tag=(EAR.src==='7'?'内环7':(EAR.src==='24'?'外环24':'内环7+外环24'));
    var name='Dynasphere_'+tag+'源_f'+f0.toFixed(2)+'Hz_'+cycles+'T0.wav';
    return {L:L,R:R,sr:sr,n:N,T:T,rms:rms,peak:pk,resid:resid,seamless:seamless,
            info:info,name:name,nSrc:m.rows.length,gain:g};
  }

  /* 16 位 PCM 立体声 WAV（小端，44 字节头） */
  function wavBytes(L,R,sr){
    var n=L.length, buf=new ArrayBuffer(44+n*4), v=new DataView(buf), i;
    function str(off,s){ for(var q0=0;q0<s.length;q0++) v.setUint8(off+q0,s.charCodeAt(q0)); }
    str(0,'RIFF'); v.setUint32(4,36+n*4,true); str(8,'WAVE');
    str(12,'fmt '); v.setUint32(16,16,true); v.setUint16(20,1,true); v.setUint16(22,2,true);
    v.setUint32(24,sr,true); v.setUint32(28,sr*4,true); v.setUint16(32,4,true); v.setUint16(34,16,true);
    str(36,'data'); v.setUint32(40,n*4,true);
    var o=44, a, b;
    for(i=0;i<n;i++){
      a=Math.max(-1,Math.min(1,L[i])); b=Math.max(-1,Math.min(1,R[i]));
      v.setInt16(o, a<0?Math.round(a*32768):Math.round(a*32767), true); o+=2;
      v.setInt16(o, b<0?Math.round(b*32768):Math.round(b*32767), true); o+=2;
    }
    return buf;
  }

  function saveWav(buf,name){
    var blob=new Blob([buf],{type:'audio/wav'});
    var url=URL.createObjectURL(blob);
    var a=document.createElement('a');
    a.href=url; a.download=name; a.style.display='none';
    document.body.appendChild(a); a.click();
    setTimeout(function(){ try{URL.revokeObjectURL(url); a.remove();}catch(e){} }, 5000);
  }

  function exportWav(cycles){
    if(!(cycles>0)) cycles=1;
    var r=renderMix(cycles);
    saveWav(wavBytes(r.L,r.R,r.sr), r.name);
    if($('vWavInfo')) $('vWavInfo').textContent=r.info;
    window.__lastWav={cycles:cycles,sr:r.sr,n:r.n,rms:r.rms,peak:r.peak,
                      resid:r.resid,seamless:r.seamless,name:r.name,
                      nSrc:r.nSrc,ms:r.T*1000};
  }

  /* 自检音：绕过 master / 压缩器 / 混响，直接到 destination */
  function selfTest(){
    buildAudio();
    if(!AUD)return;
    var ctx=AUD.ctx;
    if(ctx.state!=='running'){ try{ctx.resume();}catch(e){} }
    var t0=ctx.currentTime+0.03;
    var o=ctx.createOscillator(), g=ctx.createGain();
    o.type='sine'; o.frequency.value=1000;
    o.connect(g); g.connect(ctx.destination);
    g.gain.setValueAtTime(0,t0);
    g.gain.linearRampToValueAtTime(0.22,t0+0.02);
    g.gain.setValueAtTime(0.22,t0+0.55);
    g.gain.linearRampToValueAtTime(0,t0+0.66);
    o.start(t0); o.stop(t0+0.70);
    o.onended=function(){ try{o.disconnect(); g.disconnect();}catch(e){} };
  }

  /* 状态诊断：直接写在面板上，老师不用开控制台 */
  var lastDiagT=0;
  function diag(){
    var el=$('vAudDx'); if(!el)return;
    var now=performance.now();
    if(now-lastDiagT<350) return;
    lastDiagT=now;
    var s=[];
    s.push(AUD?('ctx='+AUD.ctx.state):'ctx 未建');
    if(AUD) s.push((AUD.ctx.sampleRate/1000).toFixed(1)+'kHz');
    s.push(EAR.playing?'播放中':'未播放');
    if(AUD&&EAR.playing) s.push((window.__audDb===undefined?-120:window.__audDb).toFixed(0)+'dBFS');
    var ua=navigator.userAgent||'', mm=ua.match(/(Edg|Chrome|Firefox)\/([\d]+)/);
    s.push(mm?(mm[1]==='Edg'?'Edge/WebView2':mm[1]):'浏览器?');
    el.textContent=s.join(' · ');
    el.style.color=(AUD&&AUD.ctx.state==='running'&&EAR.playing&&(window.__audDb>-60))?'#177245':'#b4531f';
  }

  function bindAudUI(){
    var e;
    if((e=$('bAudTest'))) e.onclick=function(){ selfTest(); };
    if((e=$('bAudRe'))) e.onclick=function(){
      buildAudio();
      if(AUD){ try{AUD.ctx.resume();}catch(err){} }
      lastDiagT=0; diag();
    };
    if((e=$('bWav1')))  e.onclick=function(){ exportWav(1); };
    if((e=$('bWav12'))) e.onclick=function(){ exportWav(12); };
    if((e=$('bWavCC'))) e.onclick=function(){
      var cc=commonCyclesEar();
      if(!cc){ if($('vWavInfo')) $('vWavInfo').textContent='当前声源含无理比（如 12 平均律）⇒ 不存在精确公共周期'; return; }
      exportWav(cc);
    };
    if((e=$('bWavN'))) e.onclick=function(){
      var v=parseInt(($('nWavCyc')||{}).value,10);
      if(!(v>0)) v=1;
      exportWav(Math.min(200,v));
    };
    /* 面板一打开就把"当前 T₀ 与公共周期"写出来，老师照着选 */
    var cc=commonCyclesEar(), f0=EAR.f0;
    if($('vWavInfo')) $('vWavInfo').textContent=
      'T₀ = '+(1000/f0).toFixed(2)+' ms · 公共周期 = '+
      (cc?(cc+' T₀ = '+(1000*cc/f0).toFixed(0)+' ms'):'无（含无理比）')+
      ' · 12 T₀ = '+(12000/f0).toFixed(1)+' ms';
    /* 调试钩子：供自动化核验，正常使用不依赖 */
    window.__aud={make:renderMix, gains:mixGains, measure:measure,
                  exportWav:exportWav, selfTest:selfTest,
                  commonCycles:commonCyclesEar,
                  bytes:function(c){ var r=renderMix(c); return wavBytes(r.L,r.R,r.sr); },
                  ctx:function(){ return AUD; }};
  }
