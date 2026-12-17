#!/usr/bin/env python3
"""Prepara il sito per la pubblicazione: nuovo numero di versione, controllo aggiornamento nelle pagine
e link ai PDF/pagine con ?v=versione, così i browser non usano copie vecchie.
Da eseguire PRIMA di ogni commit: python3 _strumenti/stamp.py
(La cartella _strumenti non viene pubblicata da GitHub Pages.)"""
import os,re,time,json
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD=time.strftime('%Y%m%d%H%M%S')
open(os.path.join(ROOT,'version.json'),'w').write(json.dumps({"build":BUILD})+"\n")
SNIP='''<!--AGG--><script>
(function(){
 var B="%(b)s",t0=Date.now(),touched=false,last=0;
 ['click','keydown','touchstart'].forEach(function(e){addEventListener(e,function(){touched=true},{once:true,passive:true})});
 function banner(){
  if(document.getElementById('agg'))return;
  var d=document.createElement('div');d.id='agg';d.setAttribute('role','alert');
  d.style.cssText='position:fixed;left:0;right:0;bottom:0;z-index:99999;background:#b71c1c;color:#fff;padding:14px 16px;font:bold 18px Verdana,Arial,sans-serif;text-align:center';
  d.innerHTML='\\u00c8 disponibile una versione aggiornata. <button id="aggb" style="font:inherit;margin-left:8px;padding:8px 16px;border-radius:8px;border:2px solid #fff;background:#fff;color:#b71c1c;cursor:pointer">Aggiorna</button>';
  document.body.appendChild(d);document.getElementById('aggb').onclick=function(){go(true)};
 }
 function go(){
  fetch(location.href,{cache:'reload'}).then(function(){location.reload()},function(){location.reload()});
 }
 function check(){
  if(Date.now()-last<30000)return;last=Date.now();
  fetch("%(v)s?t="+Date.now(),{cache:'no-store'}).then(function(r){return r.json()}).then(function(v){
   if(!v||!v.build||v.build===B)return;
   var tried=false;try{tried=sessionStorage.getItem('agg_'+v.build)==='1'}catch(e){}
   if(!tried&&!touched&&Date.now()-t0<10000){try{sessionStorage.setItem('agg_'+v.build,'1')}catch(e){}go()}
   else banner();
  }).catch(function(){});
 }
 check();
 document.addEventListener('visibilitychange',function(){if(!document.hidden)check()});
})();
</script><!--/AGG-->'''
# Barra «Indietro / Avanti» nel ripasso guidato, solo se aperto da un percorso (?p=3es-luna/ing-scritto/3)
PERC='''<!--PERC--><script>
(function(){
 var m=/[?&]p=([34]es-(?:stella|luna)\\/[a-z-]+)\\/(\\d)(?:&|$)/.exec(location.search);if(!m)return;
 var u='%(r)spercorsi/'+m[1]+'/passo-',n=+m[2],s='flex:1;text-align:center;border-radius:12px;padding:12px 8px;font:bold 18px Verdana,Arial,sans-serif;text-decoration:none;';
 var st=document.createElement('style');st.textContent='body{padding-bottom:90px}@media print{#perc{display:none!important}body{padding-bottom:0}}';document.head.appendChild(st);
 var d=document.createElement('div');d.id='perc';d.style.cssText='position:fixed;left:0;right:0;bottom:0;z-index:99998;background:#efe7d0;border-top:2px solid #d9d2bf;padding:10px 16px;display:flex;gap:10px';
 d.innerHTML='<a style="'+s+'background:#fff;color:#22314d;border:3px solid #22314d" href="'+u+n+'.html">\\u2190 Indietro</a><a style="'+s+'background:#1b5e20;color:#fff;border:3px solid #1b5e20" href="'+u+(n+1)+'.html">Avanti \\u2192</a>';
 document.body.appendChild(d);
})();
</script><!--/PERC-->'''
n=0
for dp,dirs,files in os.walk(ROOT):
    dirs[:]=[d for d in dirs if not d.startswith('.') and not d.startswith('_')]
    for f in files:
        if not f.endswith('.html'):continue
        p=os.path.join(dp,f);s=open(p,encoding='utf-8').read()
        rel=os.path.relpath(dp,ROOT);depth=0 if rel=='.' else len(rel.split(os.sep))
        vp='../'*depth+'version.json'
        s=re.sub(r'<!--AGG-->.*?<!--/AGG-->','',s,flags=re.S)
        s=re.sub(r'<!--PERC-->.*?<!--/PERC-->','',s,flags=re.S)
        sn=SNIP%{'b':BUILD,'v':vp}
        if f=='ripasso-guidato.html':sn=PERC%{'r':'../'*depth}+sn
        s=s.replace('</body>',sn+'</body>',1) if '</body>' in s else s+sn
        if 'http-equiv="Cache-Control"' not in s:
            s=s.replace('<head>','<head><meta http-equiv="Cache-Control" content="no-cache, must-revalidate">',1)
        s=re.sub(r'href="((?!https?:|mailto:|#)[^"?#]+\.(?:pdf|html))(?:\?v=\d+)?"',lambda m:'href="%s?v=%s"'%(m.group(1),BUILD),s)
        open(p,'w',encoding='utf-8').write(s);n+=1
print('versione',BUILD,'- pagine aggiornate:',n)
